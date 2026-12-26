ACCEPTED (after a reviewer's fix, 2026-11-15) - 1 BLOCKER found and fixed by me through gen_wa.py (heritage file name); notes

# Review of batch WA (sixteen animals: 34 units, 16 spawn rules, 20 buildings, 6 tales + 5 taxon merges)

Reviewer: r8-rev-world, under DECISIONS_R8 10 (fix through the generator, one pass). Read: `notes_WA.md`, the
generator's writers and the staged files (spawn rules in full, heritage entries, folklore texts); engine read:
`CvXMLLoadUtilitySet.cpp` 810 and 1793-1904 (`LoadGlobalClassInfo`), `CvXMLLoadUtilitySetMod.cpp` 243-335 and 438-447
(`MLFEnumerateFiles`, `loadModControlArray`), `Caveman2Cosmos.ini` (`ModularLoading = 0`), `CvHeritageInfo.cpp` 33-68,
`CvGlobals.h` 272-293 (`copyNonDefaultDelayedResolutionVector`), `CvGame.cpp` 5995-6013 and 6150-6230 (spawn latitude
and density), `CvPlot.cpp` 5705 (`getLatitude` in degrees).

Runs after my fix (2026-11-15): `gen_wa.py` -> 34 units, 16 spawns, 20 buildings, 6 heritages + 5 merges;
`verify_wa.py` -> `1762 checks, 0 failures, 0 warnings`; `validate_r8.py staging\WA` -> `ERRORS: 5 WARNINGS: 0`, all
five "Type already exists" on the intended merge entries HERITAGE_TAXON_* (tool gap: a heritage merge cannot sit in a
zDepend_ file - see 1; asked `r8-tools-val` to let HERITAGE_ merges in `HeritageInfos.xml` pass, as it does for
PROPERTY_ / IMPROVEMENT_). The 16 `UNIT_SUBDUED_HZ_` naming errors no longer appear in validate_r8 (coordinator's
decision).

## Findings

1. **BLOCKER (fixed by me) - the tales would never have loaded.** With `ModularLoading = 0` (the mod's ini) module
   files come from `loadModControlArray` -> `MLFEnumerateFiles`, which lower-cases a file name, cuts it after its LAST
   `_civ4` and compares the rest with `<root>.xml`. The heritage root is `HeritageInfos` (no CIV4), so a module file
   must be called exactly `HeritageInfos.xml` (ENGINE_FACTS_R8_SOCIETY 1.1, FAITH 5; validate_r8 R8-H1). The notes'
   reading (`modules\*_HeritageInfos.xml`) is the `isModularXMLLoading()` branch, which this mod does not run. So
   `Horizons_WA_HeritageInfos.xml` and `zDepend_Horizons_WA_HeritageInfos.xml` were invisible to the game: six
   heritage Types undefined while 6 subdued units name them, and the 5 taxon merges lost.
   **Change made:** `gen_wa.py` now writes ONE file `Modules\Horizons\HeritageInfos.xml` - the six tales, then the five
   merge entries (the core heritage file loads before any module file, so the taxa exist when the merges arrive) - and
   deletes the two old names; docstring updated. `verify_wa.py` reads the new file (tales = `HERITAGE_HZ_*`, merges =
   the rest) and has one new check that no heritage file is left under an unloaded name. The install tool copies every
   `.xml` of `Modules\Horizons` and owns the folder, so the file installs and uninstalls like the others. Only WA ships
   a heritage file; any later batch that needs one must add to this file (one per folder).
2. **NOTE - heritage merges (the coordinator's WA-2 question): sound by the source.** A module entry with an existing
   Type is read into a new object and `copyNonDefaults(old)` is called: `CvHeritageInfo::copyNonDefaults` keeps the
   live texts and button (base class), PrereqTech (copied when the merge has none), era commerce (`IDValueMap` union),
   property manipulators (sources added) and APPENDS PrereqOrHeritage (`copyNonDefaultDelayedResolutionVector`
   inserts the old list after the new one). It does not copy `bNeedLanguage`; no HERITAGE_TAXON_* sets it (checked by
   verify_wa). Still a game test (WA-2), now possible because the file loads.
3. **NOTE - spawn rules.** Latitudes in true degrees are right: the spawn test compares `CvPlot::getLatitude()`
   (minutes / 60) or the signed raw value with the rule's numbers, no scaling. Densities are the relatives'; the
   flood guard is the engine's per-player cap - no spawn on a plot whose area already holds one animal of that NPC
   player per `iMinAreaPlotsPerPlayerUnit` (10) plots (CvGame.cpp 6195-6203), which is shared by all species of that
   player, so 16 more species do not raise the number of animals an area can hold, only their variety. `bNeutralOnly`
   (default) keeps them off owned land - in the player's 161-city game they appear only in the wilds. On the Sol map
   the latitude of an Earth plot is computed over the whole map height (a live-wide matter, the same for all 287 live
   rules).
4. **NOTE - the two myths on secondary sources: acceptable as written.** The Tukanoan anaconda-canoe origin (the first
   people carried up the Negro and Vaupes in an ancestral anaconda and set ashore in an order that ranks the groups) is
   the standard account of Reichel-Dolmatoff and Stephen Hugh-Jones; the Lele pangolin cult (the anomalous animal;
   initiates who had fathered a son and a daughter by one wife; eating it for fertility) is Mary Douglas's (1957, The
   Lele of the Kasai 1963, Purity and Danger 1966). Both texts stay general, attribute, and use the past where the
   source is mid-century fieldwork - respectful toward living peoples. Spot-checked the other folklore facts a reader
   would notice (Sem priest and Ay in KV62, Benin leopards, Huehuecoyotl, the Klagenfurt lindworm 1335 / 1590, the
   Essex 1820, the Pfeilstorch 1822 at Kluetz and Rostock, the white stork as national bird of Lithuania, Belarus and
   Poland, Guatemala's quetzal 1925, L'Estrange's dodo about 1638) - right. No quotations.
5. **NOTE - file names otherwise right:** `Horizons_WA_CIV4SpawnInfos.xml` matches the `CIV4SpawnInfos` root through
   the `_civ4` cut (live precedent Megafauna); units, buildings and art defines follow the house names.
6. **NOTE - accepted dependencies:** `UNIT_SUBDUED_HZ_<X>` (Biodome name reader) and the Megafauna module's four
   military standards (loaded in the player's game) are the coordinator's decisions.

## Changed files (all through the generator)

`staging\WA\_work\gen_wa.py` (heritage writer, docstring), `staging\WA\_work\verify_wa.py` (reader + 1 check);
regenerated: `staging\WA\Modules\Horizons\HeritageInfos.xml` (new); removed: `Horizons_WA_HeritageInfos.xml`,
`zDepend_Horizons_WA_HeritageInfos.xml`; the other WA files were rewritten unchanged in content.
