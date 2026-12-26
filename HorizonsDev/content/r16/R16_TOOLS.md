# Round 16 "Sunward" - the tools (tools agent `r16-census`, 2026-12-07)

`HZ` = `<mod>\HorizonsDev`, `R16` = `HZ\content\r16`, `T16` = `R16\tools`. Python 3.11, always `python -B`. Every
tool here reads the live game and `HZ\tools` READ ONLY and writes only inside `R16`. They are copies of round 15's
tools (`HZ\content\r15\tools`) with round 16's facts in `T16\hz_r16.py`.

## A. Author tools ready

Proven 2026-12-07 on the throw-away probe batch ZZ: `python -B T16\prove_r16.py` -> `T16\_proof\prove_r16.txt`,
last line `PROOF: PASS`. The clean probe holds one piece of every kind round 16 stages: an ordinary building at
Swarm Orchestration, a capital marker and a space effect building (ST form), a story gated on `hzSunwardStory`, the
two sparse cost entries (DY form), a sparse unit merge entry (MF form), and a FeatureChange build + placeholder
improvement + plain feature copied from round 12's KS (MF form). Clean probe: `ERRORS: 0` (10 warnings, all of the
probe's own texts / art). The faulted copy carries 14 faults, each caught by its rule (F1-F14 in the proof log;
F14 added 2026-12-07 with section C: a cost entry outside its zDepend_ file);
names: claim, clash, plan row of another batch, release. The probe folders are deleted again.

### Where you write

`R16\staging\<B>\` (never `HZ\staging`), laid out as PRIMER section 1:

| what | path under `R16\staging\<B>\` |
|---|---|
| module XML | `Modules\Horizons\Horizons_<B>_CIV4<Kind>.xml`; MF's unit merge entries in `Modules\Horizons\zDepend_Horizons_MF_CIV4UnitInfos.xml` |
| art defines | `Modules\Horizons\Horizons_<B>_CIV4ArtDefines_<Kind>.xml` (MF features, ST / DY buttons) |
| models (MF, by `r16-look`) | `Assets\art\...` as the art defines name them (`plan\models_r16.tsv`) |
| texts | `XML\GameText\Modules\Horizons\Horizons_<B>_CIV4GameText.xml` |
| Python (SW, SU only) | `Python\Contrib\HzSunward.py` ... as it will sit under `Assets`; SW's fenced blocks in `_work\blocks_SW.md` |
| generator, notes, art requests, sources | `_work\gen_<b>.py`, `_work\notes_<B>.md`, `_work\art_<B>.tsv`, `_work\...` (anything under a `_` folder is never installed or validated) |

### The commands (run from anywhere; paths may be relative)

    python -B HZ\content\r16\tools\names_r16.py "Some Name" TYPE_X="Some Name"     search (exit 1 on an exact clash)
    python -B HZ\content\r16\tools\names_r16.py --mine MF FEATURE_HZ_SW_X="Name"   search + CLAIM the free ones for MF
    python -B HZ\content\r16\tools\names_r16.py --batch MF                        your staged names against everything
    python -B HZ\content\r16\tools\names_r16.py --release MF TYPE | "Name"         drop a claim;  --claims [MF] lists them
    python -B HZ\content\r16\tools\validate_r16.py HZ\content\r16\staging\MF      last line "ERRORS: n  WARNINGS: m"
    python -B HZ\content\r16\tools\validate_r16.py --rules                         every rule (R11-*, R13-*, R16-*)
    python -B HZ\content\r16\tools\cost_r16.py TECH_HZ_SWARM_ORCHESTRATION         house prices at that technology
    python -B HZ\content\r16\tools\cost_r16.py check HZ\content\r16\staging\DY     every building priced
    python -B HZ\content\r16\tools\hz_r16.py                                       registry, plan counts, files present

- **Names** are judged against every Type and display name of the game AS INSTALLED (rounds 1-15,
  `T16\names_existing_r16.tsv`, 25,829 rows + city names), the other round-16 batches, the claims
  (`T16\claims_r16.tsv`, written under a lock). A plan row of ANOTHER batch (`plan\items_r16.tsv`, `events_r16.tsv`)
  prints a `PLANNED` line and is never claimed for you; your own plan rows are no clash. The live entries the plan
  restates on purpose (DY: `TECH_KARDASHEV_ASCENSION`, `BUILDING_DYSON_SWARM_COORDINATOR`; MF: the three units) are
  no names of round 16 and never clash.
- **Validator** = round 13's validator stack run with round 16's facts (`T16\r16_as_r11.py`): registry
  `BATCHES_R16.tsv`; nothing before LIVE column 171; no planned technology; every Type the plan names is a FIXED
  Type (one batch may name another's - SW's Python names ST's markers - and an unstaged one is a warning, R11-FIX,
  until its owner stages it); judging base `T16\hz_refs_r16.json` (the game as installed today, rounds 1-15). Plus
  the round-16 rules (full text: `--rules`):

| rule | what |
|---|---|
| R16-CUTOFF | main technology (building / unit / build / improvement PrereqTech, trigger AND / OR techs) at live column 171 or later |
| R16-GATE | a trigger with no technology passes when every building of its BuildingsRequired is a round-16 marker or plan building |
| R16-KIND | by group: SW / SU trigger + event + Python; ST BuildingInfo + its own BuildingArtInfo; MF UnitInfo, BuildInfo, ImprovementInfo, FeatureInfo, their art defines, NewConceptInfo, hints; DY BuildingInfo + BuildingArtInfo + the one TechInfo cost entry; SF trigger + event; SP no XML. Python only in SW / SU |
| R16-PREFIX | every NEW Type carries `_HZ_SW_` (R16-OVR entries exempt) |
| R16-MARK | markers (ST, the Keystone in DY) and effect buildings: iCost -1, no PrereqTech; markers bNeverCapture 1; effect buildings (`RECTENNA_Bn`, `FEEDSTOCK`) name EXACTLY the seven space map categories CISLUNAR LUNAR MARTIAN VENUSIAN JOVIAN SOLAR_SYSTEM TITANIC; a marker Type outside ST / DY is an error |
| R16-OVR | the only live entries restated: DY's two cost entries, exactly `<Type>` + `<iCost>`, only in `zDepend_Horizons_DY_CIV4TechInfos.xml` / `zDepend_Horizons_DY_CIV4BuildingInfos.xml` (section C); MF's three unit merge entries, only in `zDepend_Horizons_MF_CIV4UnitInfos.xml` (tags to restate: section C) |
| R16-STORY | every trigger gated (PythonCanDo of round 16 or BuildingsRequired); plan rows naming `hzSunwardStory` carry it; the pulse `EVENTTRIGGER_HZ_SW_PULSE` names `hzSunwardPulse` |
| R16-PLAN | a Type the plan gives to another batch is an ERROR; a Type the plan does not name is a WARNING (say why in notes) |
| R16-EVERY | no `GlobalBuildingExtraCommerces` |
| R16-HOME | no disabled or bGlobal technology |
| R16-ASCII | ASCII bytes only in staged XML |
| R16-FEAT / R16-REPEAT / R16-ART | round 12's KS teachings for MF: plain `FEATURE_HZ_SW_*` features are not judged as natural wonders (iAppearance -1 still is); FeatureVariety may repeat; a Horizons `.nif` named by an art define must be delivered under `staging\<B>\Assets\art` and pass `art3d\nifkit.py verify` |
| R16-HOOK / R16-PYTEXT | `hzSunwardStory` / `hzSunwardPulse` (and every `def hz...` in `staging\SW\_work\blocks_SW.md`) are known hooks (Stage B writes them into `CvRandomEventInterface.py`); text keys read by SW / SU Python are not "unreferenced" |

- **Prices**: house cost table at the technology's cost column (ordinary x1, National Wonder x2, World Wonder x6).
  Swarm Orchestration (177, cost column 126): 9,105 / 18,210 / 54,630. Round 16 plans no priced building: markers and
  effect buildings are iCost -1, the Keystone too; the Coordinator entry carries the plan's 80,000 on purpose.
- **Texts**: ASCII only, no percent sign, no ":" in a Description (R13-COLON - the game cuts the name there; use a
  dash or a comma), PRIMER 5 word windows (a space-only building's pedia 60-110 words).
- **Python (SW, SU)**: the validator checks placement only; the game's Python is 2.4 (test under python24 as
  `PY_BRIEF_R16.md` says).
- **Art requests**: `_work\art_<B>.tsv`, columns `id kind subject brief` (round 14's form); ids `hz_sw_<name>`.
- **Leftovers**: `T16\_cache` (the validator's merge-entry cache) and `T16\_proof` are the tools' own.

Rebuild the judging base only after an install (reads the live game, about 2 min each, writes into `T16`):
`python -B HZ\content\r14\tools\run_guarded.py "<R16>" HZ\content\r16\tools\build_refs_r16.py` and the same with
`build_names_r16.py` (done 2026-12-07: rounds 1-15 as installed).

## B. Batch ST - the 33 markers and effect buildings

Staged 2026-12-07 from ONE generator, `staging\ST\_work\gen_st.py` (round 15's LK form; never hand-edit the XML -
change a table in the generator and run it again; it writes only files whose text changed and stops with
`PLAN MISMATCH` when a Type, name or effect number of `plan\items_r16.tsv` no longer matches it):

    python -B HZ\content\r16\staging\ST\_work\gen_st.py
    -> ST: 33 buildings, 33 art defines, 99 texts, 7 button requests
    python -B HZ\content\r16\tools\validate_r16.py HZ\content\r16\staging\ST
    -> ERRORS: 0  WARNINGS: 0          (names_r16.py --batch ST: 0 clashes)

| file | holds |
|---|---|
| `Modules\Horizons\Horizons_ST_CIV4BuildingInfos.xml` | 33 buildings: 26 markers (First Field 1, Stage 1-5, Research Beam B1-B128 8, Industry Beam B1-B32 6, Mirror Beam B1-B16 5, Feedstock on Hand 1) + 7 effect buildings (Beam Receiver B1-B32 6, Collector Feedstock 1) |
| `Modules\Horizons\Horizons_ST_CIV4ArtDefines_Building.xml` | 33 own art defines (DT / LK form, empty NIF / KFM) naming 7 buttons |
| `XML\GameText\Modules\Horizons\Horizons_ST_CIV4GameText.xml` | name, `_PEDIA` (88-107 words), `_STRATEGY` (no digits) for each |
| `_work\art_ST.tsv` | the art table: 6 shared buttons + First Field's own (`id kind subject brief`) |

* Every building: iCost -1, no PrereqTech, bNeverCapture 1, bNukeImmune 1, fVisibilityPriority 1. Markers name LK's
  eight map categories (EARTH included: the capital may be anywhere); the effect buildings name EXACTLY the seven
  space categories of the Swarm Rigger, so `CvCity::setFreeBuilding` never gives them to an Earth city.
* Effects (plan section D): First Field +50 culture (CommerceChanges); Research Beam Bn +600 x n research and, from
  B4, +n/4 percent research empire-wide (GlobalCommerceModifiers); Industry Beam Bn `FreeBuilding` Beam Receiver Bn;
  Beam Receiver Bn +80 x n hammers (YieldChanges) and +n percent production (YieldModifiers); Feedstock on Hand
  `FreeBuilding` Collector Feedstock; stages, Mirror Beams and Collector Feedstock have no XML effect (Python reads them;
  the Collector Cohort of MF names `BUILDING_HZ_SW_FEEDSTOCK` in PrereqAndBuildings).
* NAME CHANGE against the plan: the stage markers are `The Sun's Swarm - Glitter` ... `- The Swarm Entire` (dash, not
  colon: R13-COLON). Recorded in `INTERFACE_CHANGES_R16.md`; the generator's `NAME_FIX` holds both forms.
* Buttons (7 pictures, `Art/Interface/Buttons/Horizons/<id>.dds`): `hz_sw_first_field` (1 define), `hz_sw_stage` (5),
  `hz_sw_beam_research` (8), `hz_sw_beam_industry` (6), `hz_sw_receiver` (6), `hz_sw_beam_mirror` (5),
  `hz_sw_feedstock` (2: Feedstock on Hand + Collector Feedstock). The art build writes the pictures from `art_ST.tsv`;
  `own_building_defines()` sees ST's own defines and writes no second one.
* Anchors in the texts: Dyson's paper of 1960 (First Field, stages 4-5), microwave power to a rectenna at Goldstone
  1975 (Receiver), Oberth 1923 and Znamya 2 1993 (Mirror Beam), IKAROS 2010 (Feedstock). No living private person,
  no brand.

## C. The two sparse cost entries of batch DY, proven in the source

Source = the installed engine's (`C:\Users\jeffr\HorizonsStore\engine\c2cbuild18\Sources`, rebuilt18; its merge,
read and copy functions of buildings and units are byte-identical to `HZ\engine\c2c\Sources`, techs differ only in two
round-15 improvement lines). Written 2026-12-07 by the tools agent; no game was started.

**Verdict: the sparse way is SAFE for both entries, in the batch's zDepend_ files.** Write exactly this, nothing more:

`staging\DY\Modules\Horizons\zDepend_Horizons_DY_CIV4TechInfos.xml`

    <?xml version='1.0' encoding='UTF-8'?>
    <!-- Horizons module, batch DY (round 16 "sunward"): sparse cost entry for a live technology. Engine merge
         (CvXMLLoadUtilitySet.cpp 1640-1670): only iCost changes; every other tag keeps the core value. -->
    <Civ4TechInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TechnologiesSchema.xml">
    	<TechInfos>
    		<TechInfo>
    			<Type>TECH_KARDASHEV_ASCENSION</Type>
    			<iCost>650000</iCost>
    		</TechInfo>
    	</TechInfos>
    </Civ4TechInfos>

`staging\DY\Modules\Horizons\zDepend_Horizons_DY_CIV4BuildingInfos.xml`

    <?xml version='1.0' encoding='UTF-8'?>
    <!-- Horizons module, batch DY (round 16 "sunward"): sparse cost entry for a live building of Pepper2000. -->
    <Civ4BuildingInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4BuildingsSchema.xml">
    	<BuildingInfos>
    		<BuildingInfo>
    			<Type>BUILDING_DYSON_SWARM_COORDINATOR</Type>
    			<iCost>80000</iCost>
    		</BuildingInfo>
    	</BuildingInfos>
    </Civ4BuildingInfos>

DY's own new buildings (the Keystone and its art define) stay in `Horizons_DY_CIV4BuildingInfos.xml` /
`Horizons_DY_CIV4ArtDefines_Building.xml`; never mix a cost entry into them (the validator refuses it: R16-OVR, fault
F14 of the proof). No `bForceOverwrite`, no `Description`, no restated tags: the reasons are below.

**1. Loader path.** The player's ini has `ModularLoading = 0`, so `LoadGlobalClassInfo` takes the MLF branch
(CvXMLLoadUtilitySet.cpp 1872-1883): first the core folder (1816-1826), then `loadModControlArray`
(CvXMLLoadUtilitySetMod.cpp 438-447), which walks the module folders in MLF order. The MLF lists Pepper2000 before
Horizons (`Assets\Modules\MLF_CIV4ModularLoadingControls.xml` lines 20-21 and 32-33), and within a folder files come
in the folder's own order (`FindFirstFile`, MLFEnumerateFiles 243-312; on NTFS alphabetical, so `zDepend_` follows
every `Horizons_` file). A file is taken when its name ends in `_CIV4TechInfos.xml` / `_CIV4BuildingInfos.xml`
(MLFEnumerateFiles 296-312). Techs load at CvXMLLoadUtilitySet.cpp 813 and buildings at 847, both NOT two-pass, so
the plain merge path applies: an entry whose Type exists is read into a new object, `copyNonDefaults(old)` fills every
field the new one left at its default, the old object is deleted and the new one takes its index (1640-1670;
`bForceOverwrite` absent = merge, 1597-1599). So the entry that loads LAST supplies its non-default values. Our files
load after the core tech file and after `Pepper2000\P2K_CIV4BuildingInfos.xml` (the only full entries of the two
Types - checked: no other file under Assets\XML or Assets\Modules defines either Type, `Horizons_TX_CIV4TechInfos.xml`
does not restate the capstone). A sparse entry that loaded BEFORE the full one would lose its iCost - that is why
the zDepend_ name is required, not only house style (PRIMER_R11 line 22).

**2. What each entry keeps and loses.**
* Tech: `iCost` is read with default 0 (CvInfos.cpp 1421) and taken from the old entry only when the new one is 0
  (1590): 650000 stays. Every tag the live entry has is copied: Description / Civilopedia / Button (CvInfoBase
  copyNonDefaults), Advisor (copy line +11 from 1577), Era (+15), iAsset (+24), bTrade (+28, a 0 stays 0), grid X/Y
  (+48/+49), Flavors (+100), Quote / Sound / SoundMP (+113..+115), AND / OR prerequisites united
  (`copyNonDefaultDelayedResolutionVector`). The only tech tags with no copy line are `bDCMAirBombTech1/2`
  (read 1468-1469); the live entry has neither. Loses: NOTHING.
* Building: `iCost` read with default -1 (CvBuildingInfo.cpp 2234), copied only when the new one is -1 (3474):
  80000 stays. The four tags a building merge loses (`GreatPeopleUnitType` 3446 is copied but resolved from the merge
  entry's own text in pass 3 at 3386, `PropertySpawnUnit`, `bFreshWater`, `iDCMAirbombMission` - memory note and
  `HZ\tools\rehome_model.py` LOST line 152): the live Coordinator has none of them (checked in P2K_CIV4BuildingInfos.xml,
  comments blanked). Its other tags are all copied: ArtDefineTag / MovieDefineTag, PrereqTech (+42 from 3395),
  VictoryPrereq, bNukeImmune, iHurryCostModifier, iConquestProb, fVisibilityPriority, bForceNoPrereqScaling,
  iPrereqPopulation, iMaxGlobalInstances (copied while -1), VictoryThresholds (959-965 of the function), map categories
  united (4245), PrereqInCityBuildings united, PrereqAmountBuildings copied (4373). Loses: NOTHING.
* Units (for MF; same path, units load at CvXMLLoadUtilitySet.cpp 856): the live Rigger, Orbital Assembly Swarm and Belt Prospector
  (`Horizons_DS / _RR / _MS_CIV4UnitInfos.xml`) each carry `FormationType` FORMATION_TYPE_DEFAULT and none of
  `CivilizationNames`, `ExtraHoverText`, `iAttackCombatModifier`, `iDefenseCombatModifier`. Restate
  `<FormationType>FORMATION_TYPE_DEFAULT</FormationType>` in each entry (CvUnitInfo.cpp 4362 / 5854: the default
  string makes the engine take the live value; without the tag the live value is lost). `Builds` is UNITED
  (CvUnitInfo.cpp 4209, copy via `CopyNonDefaultsFromVector`, CvXMLLoadUtility.h 679-691): list ONLY the new
  BuildType(s), the live builds stay. So an MF entry is `<Type>`, `<Builds><BuildType>BUILD_HZ_SW_...</BuildType></Builds>`,
  `<FormationType>FORMATION_TYPE_DEFAULT</FormationType>`, in `zDepend_Horizons_MF_CIV4UnitInfos.xml`.

**3. The weave tools.** They never see the DY file: `techweave.py` reads the core tech file and the one module file
`weave_conf.MODULE_XML` = `Horizons_TX_CIV4TechInfos.xml` (weave_conf.py 104-106); the capstone stays a core
technology for them, its grid cell and prerequisites are unchanged (the entry restates neither), so verify / the
mandatory-path checks (techweave.py 1217-1318) are untouched, and their cost reports keep printing 6,000,000.
`apply_core_patch_techs.py` `module_types()` (336-353) walks every module tech file and only collects Types to prove
that nothing the patched core file names is missing: the extra file adds a Type that is already in core, harmless.
Building costs follow the grid column (`build_cost_columns.py`), never a tech's iCost. The probe ran the full
validator stack with the entry in place: `techweave.py verify: ok`, base messages on the two restated entries dropped
and judged by R16-OVR.

**4. Removal.** Delete the two files: the next start reads the core and Pepper2000 entries unchanged (6,000,000 and
160,000); no XML anywhere is edited, so nothing has to be put back. Info values are read from XML at every start and,
as far as read here, not written into a save (UNVERIFIED: the save format was not re-read this round); a game saved
mid-research of the capstone keeps its research points, which then count against the old cost.

**Not safe / not needed:** `bForceOverwrite` (would replace the whole entry: every tag must then be restated);
`Horizons_DY_CIV4TechInfos.xml` as the name (works today because both full entries load earlier, but breaks if a
later Horizons file ever restated the Type); editing the core or Pepper2000 file (removal would need a backup).

## D. Stage B preparation (2026-12-07; NOTHING live changed, no assembly into HZ\final)

`SB` = `R16\tools\_stageb`. Round 15's Stage B form (one idempotent patch script per shared tool, `.bak_r16` backups,
apply / revert on the live HorizonsDev only with `--stage-b`). Everything below ran on sandbox copies; the live tools,
`HZ\staging`, `HZ\final` and the game are untouched.

**Done**

| file | what |
|---|---|
| `SB\new_tools\hz_r16.py` | goes to `HZ\tools\hz_r16.py` (loaded BY PATH as `hz_r16_tools`): registry `BATCHES_R16.tsv`, UNIT = SW SU ST MF DY SF (SP pictures only, never staged), PACK_FILES (HzSunward.py, HzSunwardData.py, HzSunwardScreen.py), TOOL_PATCHES / PATCH_PAYLOAD (SW, `blocks_SW.md` in `staging\SW\_work`), EXTRA_WATCH (init.xml), `lacking`, `mirror_problems`, `OVERRIDE_TECH_FILES` + `override_problems` (DY's sparse TechInfo file: Type + iCost of non-pack technologies only) |
| `SB\new_tools\apply_core_patch_sw.py` | the "sunward" fenced blocks, written by `SB\make_patch_sw.py` from the installed `apply_core_patch_lv.py` (same rules; `STAY_AFTER` gains `voyages`) |
| `SB\patches\patch_{core_units,integrate,assemble,test_stage,build_art}_r16.py`, `patch_all_r16.py`, `patchkit.py` | 42 edits in 5 shared tools (below) |
| `R16\tools\sync_staging_r16.py` | the mirror `HZ\staging\<B>` = byte copy of `R16\staging\<B>` + `MIRROR_R16.txt`; `sync` into `HZ\staging` only with `--stage-b` |
| `SB\sbx_blocks_r16.py` | proof of the blocks on copies of the live `CvRandomEventInterface.py` / `init.xml`: **BLOCKS: PASS** (the python block lands directly after `# horizons-voyages end`, the xml block after `<!-- horizons-voyages end -->`, the inserted text is the payload, a second apply changes nothing, revert = byte-equal, no backup left) |
| `SB\sbx_tools_r16.py` | proof of the patches on copies of the live tools: **TOOLS: PASS** (check: every edit found exactly once; apply + compile 7 files; probes: DY's file no tech-unit file, TX / core still are; hz_r16 unit and override checks; patched integrate imports with round 16 after round 15; second apply refused; revert byte-equal, nothing left) |

**What the patches teach the shared tools**

* `integrate.py` (15 edits + the two new files): registry after round 15, `--no-r16` / `HZ_NO_R16=1`, pack files,
  payload, the SW core patch, `staged` / `r16_wanted` / `r16_installed`; gather takes the WHOLE unit on the whole
  round 15 with a current mirror and refuses a malformed DY override file; install refuses a part of round 16 or a
  missing round 15; remove refuses anything older while round 16 is installed, and a part of round 16. No tech unit:
  round 16 swaps nothing and remove puts nothing back (`swap_target` returns None while round 15 stays).
  **Remove command:** `python tools\integrate.py remove SW SU ST MF DY SF` (files, the two sunward blocks, MF's models
  under `art\Terrain\Horizons\hz_sw`, the pictures; the sunward record stays in saves unread).
* `core_units.py` - **a real trap found:** DY's `zDepend_Horizons_DY_CIV4TechInfos.xml` matches the loader's tech-file
  rule, so the tools took it for a tech-unit file: gather and test_stage REFUSE it ("a tech file is installed only
  together with its core patch"), and `remove DY` would TAKE THE CORE TECH PATCH OFF before deleting it (`tech_going`,
  integrate.py about line 4166). `NOT_UNIT_TECH_FILES` makes `is_tech_file()` leave it out: it travels as an ordinary
  batch file. The weave tools still see it (harmless, section C 3).
* `assemble.py`: `--no-r16`, mirror check, `apply_core_patch_sw.py check` against the game, `validate_r16.py` over the
  six batches on the authors' tree, `--no-r16` to gather and pack. **Second trap:** once round 15 is installed,
  `validate_r15` judges round 15's own content as live (round 14 had the same bug, patch 13.1) - an installed round 15
  whose staged files equal the game's is no longer validated again (`same15`). No weave of round 16.
* `test_stage.py`: `install --r16-unit`, the refusals, SW's init.xml watched, round-16 pictures packed.
* `build_art.py`: `R16_BATCHES`, `status / render / promote --r16`, tables at the batch root (`art_MF.tsv`) or in
  `_work` (`art_ST.tsv`), event pictures 256 x 256.

**Art promote paths** (SP paints for its owners): masters `HZ\art\out\r16_<owner b>\<mode>\<id>.png` (e.g.
`r16_st\icon\hz_sw_stage.png`, `r16_sf\event\<id>.png`); `python art\build_art.py status --r16`, then
`promote --r16 [--batch=ST,MF,...]` into `art\prod`; assemble packs them. ST: `hz_sw_first_field` is a Type (its own
define stays, `own_building_defines`), the six shared ids are no Type and are packed as buttons
(`Art/Interface/Buttons/Horizons/<id>.dds`) as round 15's LK ids were. MF's models are NOT the art build's:
`staging\MF\Assets\art\Terrain\Horizons\hz_sw\*.nif` are carried by integrate (nifkit / texkit verify at gather;
`art\Terrain\Horizons` is a pack-owned, pruned folder).

**Waits for**

| what | waits for |
|---|---|
| X1 Cohort's art define + button row | r16-xml (T2 is in) |
| X2 DY's two cost entries | r16-xml (section C) |
| X3 SF's five stage triggers | r16-py's rule keys |
| SP's pictures (19 buttons, 6 event pictures) | the painter; `promote --r16` |
| `R16\INSTALL_R16.md` (the coordinator's runbook; the patches already point at it) | CONTENT FROZEN |
| the whole-round sandbox rehearsal (below) | CONTENT FROZEN |

**Sandbox proof plan (after CONTENT FROZEN, before "Stage B")** - round 15's `make_sbx_r15.py` / `prove_r15.py` form,
in `SB\sbx` only: (1) a sandbox game = copy of `<mod>\Assets` (Modules\Horizons, XML\GameText\Modules\Horizons,
Python, Config, art\Terrain\Horizons, art\Interface\Buttons\Horizons, the core tech file) + a sandbox HZ (tools, art,
content links by `HZ_R1x_DIR`); (2) `sync_staging_r16.py sync --dst <sbx>\HZ\staging`; (3) `patch_all_r16.py apply
--root <sbx>\HZ`; (4) sandbox assemble with and without `--no-r16` into `<sbx>\HZ\final`; (5) `integrate.py install
--root <sbx game>`, then `check`: 6 batches in, the two sunward blocks in, DY's file in `Modules\Horizons`, the core
tech file and `Horizons_TX_CIV4TechInfos.xml` byte-unchanged; (6) `remove SW SU ST MF DY SF`: the sandbox game
byte-equal to its state before (fingerprint), the core tech patch still on; (7) a cross-reference pass (every Type,
text key and art define of the six batches resolves; the Python names of HzSunward exist); (8) SW's python24 tests on
the assembled files. Then Stage B proper: `sync --stage-b`, `patch_all_r16.py check` (live, read only), `apply
--stage-b`, the real assemble, `test_stage.py install --r16-unit` on the bench copy, the install by `INSTALL_R16.md`.

**STAGE B DONE 2026-12-08 01:40 (r16-census)** - see `INSTALL_R16.md`. The patches are live (`.bak_r16`), the mirror
is synced, SP's 19 pictures are promoted, the real blocks are proven, every validator reports ERRORS 0, and `final\` is
assembled with round 16. The sandbox rehearsal is ALL PASS (37 checks; install / check --deep / remove byte-equal /
test stage / install again / python24). The live game equals after_p152. Nothing is installed.
