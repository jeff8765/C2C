# Round 10 "Strata" - step E1: core patch steps 1-4, build rebuilt8-e1 (agent r10-eng-core1, 2026-11-16)

Nothing under `<mod>\Assets`, `HZ\engine`, `HZ\bench`, `HZ\tools`, `HZ\final`, `HZ\catalog` was written; the game was not
started; `dllswap.py`, `verify_dll.py`, `bench.py` were not run. Line numbers: "canonical" = `HZ\engine\c2c\Sources` as
found (rebuilt7g minus G1); "patched" = the build copy after the patch. READ = read in the source.

## 0. Result

| item | state |
|---|---|
| patch | `R10\engine\apply_patches8core1.py` (35 anchored replacements in 16 files; `--check`, `--src=`) |
| build | BUILT: full FinalRelease build in `scratchpad\c2cbuild8core`, start 17:35, 63 objects in 7 m 51 s CPU (-j6), link 39 m 53 s, end 18:17:54, `exit=0` (log in `dll\rebuilt8-e1\build8e1_FinalRelease.log`; one earlier attempt at 17:32 failed in 0.05 s on incomplete deps, D11) |
| DLL | `R10\engine\dll\rebuilt8-e1\CvGameCoreDLL.dll` 10,342,400 bytes, sha1 00059adfb841e58be3b258b986eb4b5a4188712e; PDB 82,643,968 bytes, sha1 08afc2eee992; `sha1.txt`, `build8.sh` beside them |
| binary check | `pecompare.py` against rebuilt7g and against the original: "compatible at the interface level" (section 6) |
| XML | `R10\engine\core1\xml\` (3 files + 2 diffs, generator `core1\make_core1_xml.py`), NOT installed |
| parity test | prepared: `core1\parity8.py` (state + det parity against a named reference), `core1\strata_core1_layers.py` (save scenario); commands in section 7; NOT run |

## 1. State check

- `python engine\apply_patches7g.py --check` on the canonical tree: all four G1 replacements "applicable" = **G1 is NOT in
  the canonical Sources** (as NOTES_REBUILT7.md section 0 says). `apply_patches7.py --check`: E1 and F1 "applied already".
  `apply_patches7m.py --check`: "applicable" (M1 absent, correctly). `R10\ENGINE_PROBE_BUILD.md` did not exist yet.
- Build copy `scratchpad\c2cbuild8core` = fresh `cp -r` of `HZ\engine\c2c` + `apply_patches7g.py --src=<copy>\Sources`;
  `diff -rq` against the canonical tree afterwards: only `CvInfos.cpp` differs. The canonical files were last modified
  2026-11-14 23:16 (CvCity.cpp / CvInitCore.cpp, apply_patches7), i.e. before the rebuilt7g build (2026-11-15 00:48), so
  canonical + G1 = the rebuilt7g source state. (The rebuilt7g build copy `c2cbuild7` of the round-8 session no longer
  exists, so a byte compare with it was not possible.) M1 left out.
- Join with the probe: both scripts applied to two fresh copies in both orders (probe then core1, core1 then probe):
  every replacement applies and the two trees are byte-identical (`diff -rq`). The join in step E3 is mechanical.

## 2. What the patch does (steps 1-4)

Step 1 (constants, option, marks)
- `CvDefines.h` after `MAX_TEAMS` (patched 93-97): `MAX_COMPLEMENTARY_IMPROVEMENTS (2)`, `NUM_IMPROVEMENT_LAYERS (3)`.
- `CvEnums.h` (patched 880-907): `GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS` after `GAMEOPTION_UNSUPPORTED_REVOLUTION` = index
  95 (the XML has 95 options today, so it is the 96th); `enum LandUseMarkTypes` with the 16 marks of decision 14 in its
  order (`LANDUSE_CROPLAND` = 0 ... `LANDUSE_SPACE_COLLECTOR` = 15), `NUM_LANDUSE_MARKS`.
- Python enum value in `CvPythonEnumLoader.cpp` (patched 580) and `CyEnumsInterface.cpp` (patched 579).
- `CvXMLLoadUtility::SetGlobalTypes` (patched CvXMLLoadUtilitySet.cpp 556-569), after the round-6 AUTOMATE_PERFORM block:
  each mark name is registered with `GC.setInfoTypeFromString(name, index)` unless the name is already a type (then an
  `xml.log` line).
- `CvInitCore::read` (patched CvInitCore.cpp 1781-1789): see deviation D1 - the new option is set OFF between
  `setDefaults()` and the read of the saved option array.

Step 2 (`CvImprovementInfo`)
- Members appended after `m_PropertyManipulators` in a trailing `public:` / `private:` block (patched CvImprovementInfo.h
  211-233): `m_bSecondaryLayer`, `m_iLayerFamily`, `m_uiLandUseMarks`, `m_uiRefusedLandUseMarks`, `m_aiLandUseMarks`,
  `m_aiRefusedLandUseMarks`; no virtual function; getters inline / out of line; `static getLandUseMarkName`,
  `static setupLayers`.
- Read by hand at the end of `read()` (`GetOptionalChildXmlValByName` / `SetOptionalVector`), merged in
  `copyNonDefaults` (flag taken from the old entry when the new one left it false; lists united with
  `CopyNonDefaultsFromVector`), checksummed only when used (deviation D2).
- `CvImprovementInfo::setupLayers()` (patched CvImprovementInfo.cpp 1255 ff.), called at the end of
  `cvInternalGlobals::doPostLoadCaching` after the per-info loop (patched CvGlobals.cpp 3131-3133): builds the masks
  (an entry outside 0..15 is logged and ignored), the load checks, the families, and writes `Logs\HorizonsStrata.log`
  (one summary line; one line per tagged or marked type - none today).
  - Load checks (decision 13 G3, C.4): `bSecondaryLayer` on an acts-as-city, ZOC-source, goody, places-feature /
    terrain / bonus or graphical-only improvement is logged as LOAD ERROR and CLEARED (deviation D6).
  - Families: union-find over `ImprovementUpgrade`, `ImprovementPillage` and `AlternativeImprovementUpgradeTypes` edges
    whose both ends are complementary; family id = smallest member index; primary types -1. An edge from a
    complementary to a primary type is logged ("LOAD NOTE ... cross-layer").
- Python (patched CyInfoInterface2.cpp 149-157): `isSecondaryLayer`, `getLandUseMarks`, `getRefusedLandUseMarks`,
  `getLayerFamily`, `getNumLandUseMarks` / `getLandUseMark(i)`, `getNumRefusedLandUseMarks` / `getRefusedLandUseMark(i)`.

Step 3 (plot state, memory, save)
- `CvPlot.h`: ONE block directly after `m_pagingHandle` (patched 1172-1218), before the `fn` functor struct; members
  `m_aeCompImprovement[2]`, `m_aiCompUpgradeProgress[2]` (short), `mutable m_aiCompUpgradeHash[2]`,
  `mutable m_aiCompUpgradeCacheRound[2]`, `m_abCompUpgradable[2]`, `short* m_aeRevealedCompImprovement`
  (`[MAX_TEAMS * 2]`, lazy, index `team * 2 + slot`), caches `m_uiLayerMarks`, `m_uiLayerRefusals`; accessors.
- Ctor: pointer NULL before `reset()` (whose `uninit()` frees it); `uninit()` frees it; `reset()` empties the slots
  (type NO, progress 0, hash 0, cache round -1, flag false, caches 0).
- `setRevealed` (three insertions, none touching the probe's lines): un-reveal clears the team's memory of both places;
  seeing copies the truth; map trade copies each place whose memory of the giver equals the truth (as the primary does).
  Every one is guarded by "memory exists or a place is occupied", so a plot without layers does one pointer and one
  short compare more.
- `CvTeam::resetPlotAndCityData` (patched CvTeam.cpp 433) clears the team's memory of both places.
- Save: block at the END of `read` (patched CvPlot.cpp 11712-11746) and `write` (patched 12114-12134), see D4.

Step 4 (the mutator, accessors, Python)
- `setImprovementType(e)` = `changeImprovementInLayer(0, e)` (patched CvPlot.cpp 7309-7312). `changeImprovementInLayer`
  (7318 ff.) is rebuilt7g's body with five layer branches: the upgrade timer (`startLayerUpgradeTimer` /
  `stopLayerUpgradeTimer`, layer 0 = exactly the three rebuilt7g statements), the member write (+ repack of an emptied
  slot, + `updateLayerMarks()`), the teams that see the plot (layer 0: `setRevealedImprovementType` as before; else the
  whole truth of both places), and the zobrist toggle restricted to layer 0 (D3). Everything else - area / player
  counters, feature / bonus change, sight bracket, plot-group bonus bracket, culture push, plot-group update on a trade
  change of the changed layer, irrigation, yield, city happiness / health / best build, acts-as-city unit check, events,
  free specialists, AI value - runs unchanged for any layer.
- A comp write into an empty place goes to the first free slot (slots stay packed); emptying a slot moves the higher one
  down with its timer (pure data move, `repackComplementaryImprovements`).
- New CvPlot functions (patched 7537-7827): `getImprovementInLayer`, `get/setRevealedImprovementInLayer`,
  `clear/updateRevealedComplementaryImprovements`, `getNumComplementaryImprovements`, `hasImprovement`,
  `hasAnyImprovement`, `getLayerOf`, `get/set/changeLayerUpgradeProgress`, `isLayerUpgradable`, `getLayerMarks`,
  `getLayerRefusals`, `placeImprovement` (primary type -> layer 0; complementary: same family in place, else first free
  slot, else false; no land-use test yet), `removeImprovement`, `clearImprovements` (newest first).
- Python `CyPlot` (patched CyPlot.cpp 419-540, CyPlot.h 121-138, CvPythonPlotLoader.cpp 105-121): the modmod's names
  `getNumAdditionalImprovements`, `getAdditionalImprovementType(iSlot)`, `setAdditionalImprovementType(iType)` (only
  types tagged `bSecondaryLayer`), `removeAdditionalImprovementType(iType)`, `hasImprovement(iType)`,
  `getRevealedPrimaryImprovementType(iTeam)`, `getRevealedAdditionalImprovementType(iSlot, iTeam)` (both with the debug-mode
  truth, as the paper's row says); ours: `getMaxAdditionalImprovements`, `getImprovementInLayer`, `getLayerOfImprovement`,
  `hasAnyImprovement`, `getAdditionalImprovementUpgradeProgress`, `getLandUseMarks`, `getLandUseRefusals`,
  `clearImprovements`, and the TEST / DEBUG writer `changeImprovementInLayer(iLayer, iType)` (D7). Team / slot / type
  indices are range-checked in the wrappers. Not yet: `getPillageImprovementType` (step 7), `canPlaceImprovement`
  (step 5).

Why option OFF, and option ON without layers, compute what rebuilt7g computes (READ): nothing in the game reads the
option yet; nothing in the game calls a writer of layers 1-2 (only Python can); with both slots empty every new branch
is skipped (`iLayer == 0` paths are the rebuilt7g statements; the `setRevealed` / team-reset additions are guarded;
the read block finds no element and keeps `reset()`'s state; the write block writes nothing); `updateLayerMarks` only
fills a cache nobody reads; the asset checksum is unchanged while no improvement uses the tags (D2).

## 3. Where the paper or the rulings did not match the source, and own decisions

D1 **Old saves would load with the option ON** (paper B.2 / E.1 say "absent = off"). `CvInitCore::read` calls
   `setDefaults()` (canonical CvInitCore.cpp 1781: every option = its XML `bDefault`) and then
   `WRAPPER_READ_CLASS_ARRAY_ALLOW_MISSING(... m_abOptions)` (1783); `CvTaggedSaveFormatWrapper::ReadClassArray` (bool,
   CvTaggedSaveFormatWrapper.cpp 3567-3641) writes only the entries the save holds. With `bDefault 1` (decision 8) a
   rebuilt7g save would come back with the option ON. Decision 11 Q7 wants it off, so step 1 sets index 95 to false
   between the two lines (guarded by "index < number of XML options"). A save that holds the option overwrites it.
D2 **Asset checksum.** The paper's route (C.8, `getDataMembers` + `CvInfoUtil`) would change the checksum even for an
   untagged XML: `IntWrapper::checkSum` calls `CheckSum(iSum, false)`, which adds 0 and ROTATES the sum (CheckSum.h
   14-28). A changed checksum makes every older save open the "modifier recalculation" popup (CvInitCore::checkVersions,
   CvInitCore.cpp 2230-2241, called from CvGame.cpp 571) and would spoil the parity runs. The three tags are therefore
   read, merged and checksummed by hand; the flag enters the checksum only when true; empty vectors add nothing
   (`CheckSumC` loops over no element). Result: same checksum as rebuilt7g until content uses the tags.
D3 **Zobrist toggle stays on the primary** in step 4 (paper C.6: "toggle when any layer present flips"). The other six
   sites of that predicate (CvPlotGroup.cpp 94 / 137 / 742, CvGameCoreUtils.cpp 3686, CvPlot setBonusType) are step 6;
   changing only the mutator now would make the seven disagree as soon as a test puts a complementary on a resource.
   Likewise NOT in step 4: the defence-damage clamp (rebuilt7g's `setImprovementType` never clamps; adding it to layer 0
   changes play - it belongs with the defence SUM of step 6), and the `setImprovementType` redirect of complementary
   types to `placeImprovement` (a placement rule: with it, a tagged type built by a worker would land in a place whose
   yields / bonus / sight are not summed until step 6). `setImprovementType(e)` keeps meaning "the primary" for now.
D4 **Save block** (paper B.4 writes it for every plot). Written only by a plot that has a complementary improvement or
   holds the memory array; element names `CvPlot::iHzCompCount`, `CvPlot::m_aeCompImprovement`,
   `CvPlot::m_aiCompUpgradeProgress`, `CvPlot::m_aiCompUpgradeHash`, `CvPlot::m_aiCompUpgradeCacheRound`,
   `CvPlot::m_abCompUpgradable`, `CvPlot::iHzRevealedCompCount`, `CvPlot::m_aeRevealedCompImprovement`. A plot without
   layers writes exactly what rebuilt7g writes. A missing element is not consumed (`Expect`, CvTaggedSaveFormatWrapper.cpp
   3896-3920: returns false and leaves the stream) and the object end skips unread ones (3815-3818), so an older save
   loads with empty places. CORRECTED 2026-11-17 (game test (b), `ENGINE_CORE1_RUN.md`): an older DLL does NOT skip the
   block - rebuilt7g stops on a save with layers with "Unreadable Save Game! Save format is not compatible
   (SkipElement)": only a MISSING element is tolerated, an UNKNOWN one is fatal to the older reader. Accepted by
   decision 26: a game that used stacked improvements stays with rebuilt8 (removing the content keeps the DLL); a save
   without layers still loads under rebuilt7g. A count other than this DLL's (a future constant) drops the
   block with a `HorizonsStrata.log` line instead of the paper's "copy what fits" (the class-enum array reader refuses a
   count mismatch as an incompatible save, 3715-3719). After reading: repack (a Type gone from the XML reads as NO) and
   `updateLayerMarks`.
D5 Masks and families are computed in ONE static pass (`setupLayers`) at the end of `doPostLoadCaching`, not in the
   per-info `doPostLoadCaching(1160)` the paper names: families need every improvement.
D6 Load checks CLEAR a refused `bSecondaryLayer` (paper: "log"); `bGraphicalOnly` added to the pseudo list (C.4 names
   the beacons as `bPlacesFeature` + `bGraphicalOnly`). So "primary only" holds whatever the XML says.
D7 Python: the raw writer `changeImprovementInLayer` is not in the paper; it is labelled TEST / DEBUG and exists so the
   save round-trip can be tested with untagged XML. `setAdditionalImprovementType` (the modmod's name) accepts only
   tagged types.
D8 Own choices where paper and rulings are silent: a team's memory of the two places is a list (not shifted by a
   repack); after a change every seeing team copies both places; the plot-group bonus bracket and the AI value refresh
   run for complementary changes too (no effect today: `isBonusExtracted` and `setImprovementCurrentValue` read the
   primary); `placeImprovement` of a primary type replaces the primary; mark names that collide with an existing type
   name are not registered (logged).
D9 Paper line numbers: all checked anchors matched (CvEnums.h 880, CvPythonEnumLoader.cpp 579, CyEnumsInterface.cpp
   578, CvXMLLoadUtilitySet.cpp 549-555, CvPlot.h 1172, CvPlot.cpp 7296-7485 / 11356 / 11722, CvInitCore.cpp 1772-1783 /
   2010-2013, CvGame.cpp 4923); small offsets: the enum-order comment is CvEnums.h 781 (paper 780), `m_PropertyManipulators`
   is CvImprovementInfo.h 207 (paper 203).
D10 Side finding (not changed, UNVERIFIED in the game): the option enum and the XML list disagree at indices 86 / 87 -
   CvEnums.h 872-873 has `GAMEOPTION_REALISTIC_BUILDING_COST, GAMEOPTION_ADVANCED_REALISTIC_CORPORATIONS`, while
   `Assets\XML\GameInfo\CIV4GameOptionInfos.xml` lists ADVANCED_REALISTIC_CORPORATIONS (655) before
   REALISTIC_BUILDING_COST (662). The DLL indexes options by enum value (CvInitCore::getOption 1145-1155), so each of the
   two options probably switches the other's code. Pre-existing; for the coordinator.
D11 Build procedure: the copy's `Tools\InstallDeps.bat` (`start /b /wait deps.exe -y -o..\Build`) returned after 9
   seconds when started through `cmd //c` from Git Bash and left a 244 KB `Build\deps` without `deps.v4.txt`; the first
   build failed at once ("Failed to spawn process for ...CvGameCoreDLL.res"). Running `Tools\deps.exe -y -o../Build` by
   hand (82 s, 260 MB) fixed it. A fresh build copy needs that step before `build8.sh`.

## 4. Anchors for the join with the probe (step E3)

Every anchor below occurs once in the rebuilt7g Sources and is NOT changed by `apply_patches8probe.py` (and no
probe anchor is changed by this script; test in section 1).

| file | anchor (before-text, first line) | probe anchor nearby |
|---|---|---|
| CvPlot.h | `CvPlotPaging::paging_handle m_pagingHandle;` + blank + `public:` + `// Algorithm/range helpers` (block inserted between) | P-A1 appends after the `fn` struct at the class end: two separate blocks; layout = rebuilt7g members, core1 block, probe block |
| CvPlot.cpp | ctor `m_aeRevealedImprovementType = NULL;` / `m_aeRevealedRouteType = NULL;` | P-B1 (`m_pFeatureSymbol = NULL;` ...) a few lines below |
| CvPlot.cpp | uninit `SAFE_DELETE_ARRAY(m_aeRevealedImprovementType);` / `...RouteType);` | - |
| CvPlot.cpp | reset `m_eImprovementType = NO_IMPROVEMENT;` / `m_eRouteType = NO_ROUTE;` | P-B3 (`m_bPlotLayoutDirty = false;` ...) above |
| CvPlot.cpp | setRevealed un-reveal: blank + `if (pCity != NULL)` + `pCity->setRevealed(eTeam, false);` | P-B11 ends just before (its 3 lines stay intact) |
| CvPlot.cpp | setRevealed reveal: blank + `if (pCity != NULL)` + `pCity->setRevealed(eTeam, true);` + `} else // Map trade` | P-B12 ends just before |
| CvPlot.cpp | map trade `if (getRevealedRouteType(eFromTeam, false) == getRouteType())` | - |
| CvPlot.cpp | read `//Example of how to Skip Element` ... `WRAPPER_READ_OBJECT_END(wrapper);` | - |
| CvPlot.cpp | write `WRAPPER_WRITE_ARRAY(... m_aExtraYield.c_array());` + blank + `WRAPPER_WRITE_OBJECT_END(wrapper);` | - |
| CvPlot.cpp | `void CvPlot::setImprovementType(...)` head (6 lines), the upgrade-timer lines, `m_eImprovementType = eNewImprovement;`, `setRevealedImprovementType((TeamTypes)iI, eNewImprovement);`, the zobrist `if ((eNewImprovement == NO_IMPROVEMENT) != ...` | - |
| CvPlot.cpp | blank + blank + `RouteTypes CvPlot::getRouteType() const` + `{` (new functions inserted before) | P-B19 inserts after `isNull()` |
| CyPlot.h | `int /*ImprovementTypes*/ getImprovementType() const;` (insert after) | P-D2 after the next line `void setImprovementType(...)` |
| CyPlot.cpp | `#include "CvPlot.h"` / `#include "CyArea.h"`; the `CyPlot::getImprovementType()` body (insert after) | P-D1 after the next function `setImprovementType`; P-C at the constructors |
| CvPythonPlotLoader.cpp | `.def("getImprovementType", ...)` (insert after) | P-D3 after the next line `.def("setImprovementType", ...)` |

Other files of this patch (the probe touches none of them except CvPlot / CyPlot / loader): CvDefines.h, CvEnums.h,
CvPythonEnumLoader.cpp, CyEnumsInterface.cpp, CvXMLLoadUtilitySet.cpp, CvInitCore.cpp, CvImprovementInfo.h/.cpp,
CvGlobals.cpp, CyInfoInterface2.cpp, CvTeam.cpp.

## 5. XML that travels with the DLL (`R10\engine\core1\xml\`, NOT installed)

| file | goes to | without it |
|---|---|---|
| `CIV4GameOptionInfos.xml` (+ `.diff`: one `GameOptionInfo` appended as the LAST entry, `bDefault 1`, `bVisible 1`) | `<mod>\Assets\XML\GameInfo\CIV4GameOptionInfos.xml` (core file; no module defines game options) | loads and plays: the option simply reads OFF. `GC.getNumGameOptionInfos()` stays 95 and `CvInitCore::getOption` returns false for index 95 (`checkBounds`, CvInitCore.cpp 1145-1155; the `FASSERT_BOUNDS` before it is empty in FinalRelease: no `/DFASSERT_ENABLE` in `.ConfigFinalRelease`, Sources\fbuild.bff 184-191, so FAssert.h 160-178 applies); `setOption` is bounds-checked (1157-1163); `setDefaults` / the save loops run to the XML count (172-180, 2010-2013); D1's line is guarded. Conversely rebuilt7g with the entry installed never reads index 95. CAUTION: installing the entry changes the asset checksum (`CvGameOptionInfo::getCheckSum`, CvInfos.cpp 21823-21831), so older saves open the modifier-recalculation popup under ANY DLL - an XML fact, not a DLL one |
| `Horizons_GE_CIV4GameText.xml` (new: `TXT_KEY_GAMEOPTION_MAP_MULTIPLE_IMPROVEMENTS` + `_HELP`, English, first wording for batch GU) | `<mod>\Assets\XML\GameText\Modules\Horizons\` | the custom-game screen shows the bare keys (only if the option entry is installed) |
| `C2C_CIV4TerrainSchema.xml` (+ `.diff`: element types `bSecondaryLayer`, `LandUseMark`, `LandUseMarks`, `RefusedLandUseMarks` before `ImprovementInfo`; the three elements at the END of `ImprovementInfo`, after `bGlobal`) | `<mod>\Assets\XML\Schema\C2C_CIV4TerrainSchema.xml` | not needed while no improvement file uses the tags; an improvement file WITH the tags and the old schema fails the validating loader (UNVERIFIED how loudly) - install the schema with or before batch GX |

`core1\make_core1_xml.py` regenerates the three files from the live ones (anchored, fails loudly); re-run it right
before installing if the live files changed. All three were checked well-formed.

## 6. Binary check (no game)

| comparison | machine / linker / image base / sections | exports | imports | result |
|---|---|---|---|---|
| rebuilt7g vs rebuilt8-e1 | same; .text 7,765,050 -> 7,775,818 virtual (+10,768), .rdata +3,920, .data +668, .reloc +1,140 | 1302 = 1302, none missing or new, ordinals equal | same 10 DLLs, same function counts (boost_python 59, python24 34, msvcp71 152 ...) | compatible at the interface level |
| original vs rebuilt8-e1 | same as above | 1302 = 1302, ordinals equal | msvcp71 151 vs 152 (the round-5 `wstring::erase`, as for every rebuilt variant) | compatible at the interface level |

- DLL 10,342,400 bytes against rebuilt7g's 10,326,016 (+16,384 raw).
- Warnings: compile `CvPlayer.cpp(7226) C4244` (the pre-existing one, present in every full build since rebuilt6 -
  NOTES_REBUILT7.md section 5) and link `LNK4089` (VERSION.dll) - exactly the warning set of the rebuilt7 full build;
  no warning from a patched file.
- No export, import or virtual table changed; CvPlot and CvImprovementInfo grew at their ends only; CvInitCore,
  CvMap, CvGame layouts untouched.

## 7. Parity tests - PREPARED, NOT RUN

Staging (coordinator, game closed): copy `R10\engine\dll\rebuilt8-e1\CvGameCoreDLL.dll` and `.pdb` into
`HZ\engine\dll\rebuilt8-e1\` (dllswap treats every folder there as a variant); add `'rebuilt8-e1'` to
`KNOWS_AUTOMATE_PERFORM` in `HZ\engine\dllswap.py` line 83 (it contains round 6's AUTOMATE_PERFORM; otherwise only a
warning). `<SAVE>` = a COPY of a big late save made with the installed XML (e.g. a round-9 bench autosave; an older save
works too, both DLLs then show the same recalculation popup). Run A with the XML of section 5 NOT installed, run B with
it installed. `verify_dll.py` itself cannot be used: it always compares with the shipped "original" (lines 97, 115, 127)
and reuses `bench\out\ref_fp` (95-98); `core1\parity8.py` is the same procedure with a named reference and its own run folders.

(a) option-OFF state parity against rebuilt7g
```
python HZ\content\r10\engine\core1\parity8.py rebuilt8-e1 <SAVE> ref=rebuilt7g steps=save,roundtrip,det1,det2 tag=e1a
```
Pass: four PASS lines and "ALL PASS" - identical FP digests (every city, every player's finances) at load and after
each player's turn; the save written by rebuilt8-e1 read by rebuilt7g gives the same digests; det1 (60 turns) and det2
(50 turns) per-turn city digests identical. Run B (XML installed, new games then start with the option ON) with
`tag=e1b steps=det1,det2` proves "option ON, no layer = rebuilt7g". After run B, the save step on an OLD save also shows
`E1 ... OPTION index 95 = 0` with the scenario's dump (D1).

(b) save round-trip under rebuilt8-e1 with layers present
```
python HZ\bench\ab.py e1_rt_write <SAVE> dll=rebuilt8-e1 ctl:scenario=<R10>\engine\core1\strata_core1_layers.py ctl:scn_mode=write ctl:scn_savefile=<HZ>\bench\out\e1_rt.CivBeyondSwordSave "stop=^E1 DONE" maxwait=600
python HZ\bench\ab.py e1_rt_read <HZ>\bench\out\e1_rt.CivBeyondSwordSave dll=rebuilt8-e1 ctl:scenario=<R10>\engine\core1\strata_core1_layers.py ctl:scn_mode=read ctl:scn_ref=<HZ>\bench\out\e1_rt_write\layers.tsv ctl:scn_refold=<HZ>\bench\out\e1_rt_write\plots_old.tsv "stop=^E1 DONE" maxwait=600
```
The write run puts IMPROVEMENT_WATERMILL / IMPROVEMENT_ARCHEOLOGICAL_SITE (no rules, debug writer) into 12 owned land
plots (6 with one place, 6 with two), removes the oldest of one full tile (a repacked slot in the save), dumps every
plot with layers or memory (types, timers, counts, masks, each team's memory) and saves. Pass: read run logs
`E1 OK READ packing`, `E1 OK roundtrip layers.tsv identical ...`, `E1 OK roundtrip plots_old.tsv identical ...`, and
rows > 0 in `E1 READ LAYERS`. Optional: the same save loaded by rebuilt7g (`dll=rebuilt7g`, `scn_mode=dump`) must load
(it skips the block) - its `plots_old.tsv` equals the write run's.

(c) a rebuilt7g save loading under rebuilt8-e1
```
python HZ\bench\ab.py e1_old_7g <SAVE> dll=rebuilt7g ctl:scenario=<R10>\engine\core1\strata_core1_layers.py ctl:scn_mode=dump "stop=^E1 DONE" maxwait=600
python HZ\bench\ab.py e1_old_8 <SAVE> dll=rebuilt8-e1 ctl:scenario=<R10>\engine\core1\strata_core1_layers.py ctl:scn_mode=read ctl:scn_refold=<HZ>\bench\out\e1_old_7g\plots_old.tsv "stop=^E1 DONE" maxwait=600
```
Pass: `E1 OK roundtrip plots_old.tsv identical` (every plot's improvement / route / owner / bonus / feature as under
rebuilt7g), `E1 READ LAYERS rows=0`, `E1 OK READ packing`, and the option line `index 95 = 0` when the XML entry is
installed (`not in the XML ... reads OFF` when not). The state digests of (a) "save" cover the cities and players.

## 8. Open risks

- Nothing is game-tested. The `CvPlot` and `CvImprovementInfo` layouts grow (appended only); the exe's only inline
  CvPlot accessor is `getOwner` (paper B.5), unchanged.
- The Python writers can create layers whose effects are not summed until step 6 (yields, bonus, sight ANY / SUM;
  counters in `setOwner` / `processArea` move only the primary). For tests only until then.
- `setRevealed` gains one guarded call per branch; `changeImprovementInLayer` for layer 0 adds two branches and
  `updateLayerMarks` (three reads): negligible, but the worker speed scenario of the AI paper should include it.
- Mark entries are resolved through the global type map: a `LandUseMark` naming some other type (e.g. a terrain) gives
  that type's index, which the mask builder cannot tell apart from a mark (only indices > 15 are caught). Batch GX's
  validator should check the names.
