# Round 7 - engine facts: technologies (read in the DLL source and live files, 2026-11-14)

`MOD` = mod root, `SRC` = `MOD\HorizonsDev\engine\c2c\Sources` (line numbers of this build; the installed DLL is the
FinalRelease configuration: `fbuild.bff` 185-191 has no `FASSERT_ENABLE`, so `FAssert` / `FASSERT_BOUNDS` are empty,
`FAssert.h` 160-178), `PY` = `MOD\Assets\Python`, `XML` = `MOD\Assets\XML`. **Nothing was run in the game.** "Inferred"
marks what was not read directly. Numbers about the live tree come from `r7_tech_facts.py` in this folder
(`python r7_tech_facts.py --tags`; it parses the core XML with a real parser and writes nothing).

## Recommendations

### (a) Where the new tech entries live

**One module file with ALL new techs:** `MOD\Assets\Modules\Horizons\Horizons_<BATCH>_CIV4TechInfos.xml`, root
`<Civ4TechInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4TechnologiesSchema.xml"><TechInfos><TechInfo>` (the element
names are matched literally by the loader's XPath; a wrong root loads nothing, silently).

* It goes through the same generic loader as every other pack file (section 1) and its techs are **appended after
  the 944 core entries**: no existing tech changes its index, so nothing that stores a raw index can shift
  (section 5), and nothing in the DLL or Python needs "index order = grid order" (section 4).
* Do NOT insert the new entries in grid order into the core file (it renumbers ~900 techs for no gain).
* Several module tech files would also load (appended in file-name order); one file keeps the unit simple.
* Fallback with the same effect, if test T1 fails: append the entries at the END of the core file (after `TECH_DUMMY`).
* The module tech file and the core patch of (b) are **one unit**. Install / remove them in one step, never one alone:

  | core file | module tech file | result |
  |---|---|---|
  | patched | present | intended |
  | restored | absent | original game |
  | patched | absent | core techs name unknown types -> -1 -> out-of-bounds access at start (section 1): **crash** |
  | restored | present | loads; new techs sit on top of old cells, nothing requires them (pedia / tree glitches) |

### (b) Grid shifts and prerequisite changes of existing techs

**Patch the core file by script; do not use module merge entries.** Reasons (section 2): a merge entry can only ADD
prerequisites (the lists are concatenated), cannot remove or replace one, cannot set a value back to 0 / false, and
silently DROPS `FirstFreeUnit`, `FirstFreeProphet` (62 live techs) and `bDCMAirBombTech1/2` (2 live techs) unless
restated. `bForceOverwrite` works but needs the whole entry restated (a second copy of the core data). A patched
core file is read by the plain, always-used loader path.

* Backup once as `XML\Technologies\CIV4TechInfos.xml.pre-horizons.bak` (the loader ignores that name; it would LOAD
  any file in that folder whose name ends in `_CIV4TechInfos.xml` as a second core file - never leave such a copy).
  Take the backup from the CURRENT live file (the older `.pre-endgame` / `.pre-stranded-sweep` backups are stale).
* Generate the live file = backup + edits, every time from the backup (idempotent). Edit only, inside existing
  ENABLED entries: the `<iGridX>` line (and `<iGridY>` if a cell moves), and the `<OrPreReqs>` / `<AndPreReqs>`
  blocks. Leave the 120 disabled entries untouched (they are hidden; their cells may be shared, section 3).
* Keep the file as it is: UTF-8 without BOM, LF line ends, pure ASCII, tabs, 137 marker comments (no commented-out
  entries). Afterwards re-parse and check with `r7_tech_facts.py` (extend it for the staged tree), and diff: only
  those tag lines may differ.
* Revert = restore the backup AND delete the module tech file, in the same step.
* **After a game was saved with a new tech owned or queued by any team, removing the techs makes that save
  unreadable** (hard error, section 5). Uninstall for such saves needs a "tombstone" tech file instead of deleting:
  the same entries (keep `Era`, `iCost`, `Advisor`, texts, button) with `bDisable` 1, `iGridX` 0 and no
  prerequisites, like `TECH_DUMMY` (follows from the code, untested: T8) - see decision D2.

### (c) Tag template

Minimal SAFE entry (every tag here is needed in practice; order as in the live file, the file is not validated):

```xml
		<TechInfo>
			<Type>TECH_HZ_EXAMPLE</Type>
			<Description>TXT_KEY_TECH_HZ_EXAMPLE</Description>
			<Civilopedia>TXT_KEY_TECH_HZ_EXAMPLE_PEDIA</Civilopedia>
			<Advisor>ADVISOR_SCIENCE</Advisor>
			<iCost>348</iCost>
			<Era>C2C_ERA_ANCIENT</Era>
			<iAsset>8</iAsset>
			<bTrade>1</bTrade>
			<iGridX>31</iGridX>
			<iGridY>7</iGridY>
			<Flavors>
				<Flavor>
					<FlavorType>FLAVOR_SCIENCE</FlavorType>
					<iFlavor>5</iFlavor>
				</Flavor>
			</Flavors>
			<OrPreReqs>
				<PrereqTech>TECH_EXISTING_LEFT_NEIGHBOUR</PrereqTech>
			</OrPreReqs>
			<Quote>TXT_KEY_TECH_HZ_EXAMPLE_QUOTE</Quote>
			<Sound>AS2D_TECH_GENERIC</Sound>
			<SoundMP>AS2D_TECH_GENERIC</SoundMP>
			<Button>Art/Interface/Buttons/TechTree/hz_example.dds</Button>
		</TechInfo>
```

Why each is needed: `Advisor` (a recommended tech with no advisor indexes `getAdvisorInfo(-1)`,
`CvDLLButtonPopup.cpp` 1470 / 2681), `iCost` >= 1 (0 = integer division by zero in the AI beeline pass,
`CvPlayerAI.cpp` 4077; negative = cost -1), `Era` (-1 indexes `getEraInfo(-1)` in the cost formula, `CvTeam.cpp`
2644), `iGridX` >= 1 (0 hides the tech from the tree but it stays researchable), `Button` (`getButton()` returns None
to the tree and the splash), `Sound` / `SoundMP` (empty strings go to exe calls, untested; `AS2D_TECH_GENERIC` exists,
`XML\Audio\Audio2DScripts.xml` 15759, 51 live techs use it), `Quote` (an empty key gives an empty quote panel; all 943
live techs have one), `Flavors` (AI), `bTrade` (default false = can never be traded; 910 live entries set 1).

Typical full entry = minimal plus, as needed: `<iPower>` (military techs, live 1..24), `<bGoodyTech>1</bGoodyTech>`
(only Prehistoric / Ancient / Classical techs have it), `<iAITradeModifier>10</iAITradeModifier>` (252 live techs),
`<iAIWeight>` (live 10 / 25 / 45 / 100), `<AndPreReqs>` with `<PrereqTech>` children, and effect tags of section 8
(`<iHealth>`, `<iHappiness>`, `<iTradeRoutes>`, `<iWorkerSpeedModifier>`, `<DomainExtraMoves>` ...). Live
conventions: `iAsset` 2-8 Prehistoric, 8 / 16 Ancient, 16 / 24 Classical, 24 Medieval, 32 Renaissance, 40 Industrial,
48 Atomic and later; quote text `"..."[PARAGRAPH:2]- Author,[PARAGRAPH:1][SPACE][SPACE]"work"`; text keys
`TXT_KEY_TECH_<NAME>`, `_PEDIA`, `_QUOTE` (the text file IS schema-validated).

### (d) Tests in the running game, in this order (each needs the one before)

0. **T0 static, no game** (validator on the staged tree = core entries after the patch + module entries): every
   prerequisite name exists and is enabled; no cycle; no `Type` twice; (x, y) unique among enabled techs, `iGridY`
   odd 1..19, `iGridX` >= 1; every OR prerequisite strictly left; eras are contiguous column blocks; every tech of
   era E has gateway(E) as a forced ancestor; `Advisor`, `Era`, `iCost` >= 1, `Button`, `Sound`, `SoundMP`, `Quote`
   present; `Era` / `Advisor` / flavor / terrain / domain names exist; texts exist; no stray `*_CIV4TechInfos.xml`
   in `XML\Technologies`. `r7_tech_facts.py` does most of this for the live core file.
1. **T1 load.** Probe: 3 new techs in the module file (one in an existing free cell, one in an inserted column, one
   chained behind another new one) + the core patch for ~5 existing techs. Start to the main menu and a new game.
   Pass: no message box; `Logs\Xml_MissingTypes.log` has no new line; `Logs\xml.log` has
   `LoadCivXml: Read ...\modules\Horizons\Horizons_..._CIV4TechInfos.xml` followed by a second
   `SetGlobalClassInfo (/Civ4TechInfos/TechInfos/TechInfo)`; in Python `GC.getNumTechInfos() == 944 + 3`,
   `GC.getInfoTypeForString("TECH_CAVE_DWELLING") == 0`, `"TECH_DUMMY" == 943`, the new types are 944.., and for a
   new and a re-linked tech `getPrereqOrTechs()` / `getPrereqAndTechs()` hold the expected indices,
   `getLeadsToTech` of the prerequisite lists the new tech, `getGridX()` is the shifted value.
2. **T2 the 2024 save loads** (a copy, with the probe installed; baseline run without the probe for comparison).
   Pass: no "Unreadable Save Game!" box (the "recalculate modifiers" question is expected, section 5); for every
   living team `isHasTech(new) == False`, progress 0; owned-tech count, `getCurrentEra()`, current research and queue
   length equal the baseline; the new techs whose prerequisites are owned are in `getAdjacentResearch` and
   `canResearch(N, True, True)`; a team owns the re-linked tech without its new prerequisite and nothing complains.
   Look at the "what to research next" popup and the research bar with no research selected (both list every
   adjacent tech).
3. **T3 research works.** `CyPlayer.pushResearch(N, True)` is True (also click it in the tree); end turns; the tech
   arrives, the splash shows, a building it unlocks can be built. Queue 5 cheap new techs: with the save's research
   rate they finish in ONE turn (section 7) - count the popups. `PythonErr.log` empty.
4. **T4 tree and pedia pictures** at the player's resolution: first / last column, an inserted column, an era border,
   the minimap, a 2-column arrow crossing an inserted column; click the minimap once, release, move the mouse (see
   trap 20); Pedia > Technologies > Chronology and one era list; a new tech's pedia page; `PythonErr.log`.
5. **T5 AI.** Autoplay 20+ turns from the old save and 60+ from a new game. Pass: each AI acquires new techs, no AI
   sits with `getCurrentResearch() == -1` for consecutive turns, no crash; AI turn time against the baseline, back
   to back.
6. **T6 save round trip.** Save with new techs owned, reload: same tech state.
7. **T7 late start.** New game with a later start era: new techs of earlier eras are owned at turn 0 (section 11).
8. **T8 removal, only on throwaway copies.** The T6 save without the techs must show the hard error (confirms the
   one-way door); the same save with a tombstone file must load.

### (e) Traps (all detailed below)

1. Unknown type in `OrPreReqs` / `AndPreReqs` (typo, `NONE`, missing module file) = crash at start, only a line in
   `Xml_MissingTypes.log` (1).
2. A prerequisite cycle (or a self reference) = infinite recursion in `pushResearch` = crash when the tech is clicked
   or chosen by an AI (13).
3. A DISABLED tech as AND prerequisite: the tech looks researchable but can never be queued; as only OR
   prerequisite: never researchable (7). No live tech has one.
4. `iCost` 0 = division by zero in the AI; omitted `iCost` = 0 (2, 12).
5. Merge entries drop `FirstFreeUnit` / `FirstFreeProphet` / `bDCMAirBombTech1/2` and concatenate lists (2).
6. Two enabled techs in one grid cell: the pedia chronology shows one twice and loses the other (3).
7. An OR prerequisite must be strictly LEFT of its tech (arrow of negative length otherwise) (3).
8. `iGridY`: only odd 1..19 exist (10 rows); nothing scrolls vertically (3).
9. Eras must stay contiguous column blocks and a tech's `Era` must be the era of its column (era backdrops) (3, 11).
10. A new tech of era E whose forced ancestors do not include E's gateway can be researched early and then jumps
    the owner's era (era movie, AI window) (11).
11. More than one OR prerequisite: AI path enumeration doubles per choice (12); keep the live convention
    "exactly one OR (the arrow), the rest AND".
12. `PrereqBuildings` / `PrereqOrBuildings` on a tech that ANY other tech needs: an AI that targets the dependant
    gets "no tech" back, keeps the target, and researches nothing until it happens to own the building (12).
13. `FreeSpecialistCounts` (shown in the help, valued by the AI) and `bEnableDarkAges` are read but never applied (8).
14. Removing techs after a save used them: unreadable save (5).
15. A queued tech is not re-checked: techs in a research queue at load bypass a new prerequisite (6).
16. Old saves: dozens of cheap back-filled techs become researchable at once - long popup, rows of buttons on the
    research bar, a burst of splash screens when several finish in one turn (6, 7).
17. `AND` mini icons share the cell's top row with the name: 4-5 icons leave ~200 px for the name (3).
18. Unlock icons beyond 11 per cell (1920 / 1600 / 1366 wide) are cut off; ~260 live techs already exceed that (9).
19. Any file `*_CIV4TechInfos.xml` in `XML\Technologies` is loaded as a core file (1).
20. Pre-existing, found while reading (not run): `CvTechChooser.scroll()` indexes `backdropPanelPos` by era number,
    but the list has entries only for the 11 visible eras -> IndexError at era 11 on every scroll since the
    hide-disabled change (3). Check `PythonErr.log` in T4.
21. Type strings are permanent: saves key every tech by its `Type` (5).

### Decisions for the coordinator

* **D1** module file for the new techs (recommended) or append to the core file (same indices, no crash state, but
  the core diff then carries every new entry).
* **D2** accept that a save which has used round-7 techs needs them forever; give `integrate.py` a tombstone
  uninstall for techs, or keep "start a new game after uninstall" and say that old-pack saves will not open.
* **D3** widen or fill: the live grid has 546 free cells inside the 136 used columns (Prehistoric 82, Ancient 36,
  Classical 31, Medieval 36, Renaissance 51, Industrial 33, Atomic 48, Information 51, Nanotech 25, Transhuman 54,
  Galactic 99). Up to 160 visible columns is what the tree drew in July 2026 before the disabled techs were hidden;
  beyond 160 is untested.
* **D4** `iCost` is a pure function of the column today (136 of 136 columns hold one value, never falling; about
  +5 percent per column, +20-30 percent at each gateway). New columns need an interpolated value.
* **D5** the back-fill experience in the old save (trap 16) - acceptable, or cap how many new techs are open at once
  by chaining them.

---

## 1. Loading

**Answer.** Techs are read in `LoadPreMenuGlobals` by the generic `LoadGlobalClassInfo`, one pass (`bTwoPass`
false), after VoteSourceInfos and before FeatureInfos / Bonus / Building / Unit / Civilization (so every later class
sees module techs). Core files first: every file in `Assets\xml\Technologies` whose lower-case name, or the part
after its last `_civ4`, equals `civ4techinfos.xml`. Then, because `ModularLoading = 0` (`MOD\Caveman2Cosmos.ini`
18), the module folders of the MLF in its order, recursively, with the same name rule. A new `Type` is appended to
the vector; an existing `Type` is merged (section 2). Tech-to-tech references are not looked up while reading: each
list element registers a (pointer -> type string) pair, and ALL pairs are resolved once, after every info class
and module file has been read. So (a) a module tech can name a core tech and (b) a core tech can name a module tech.
An unresolved string resolves to -1 with one line in `Logs\Xml_MissingTypes.log`; `doPostLoadCaching` then calls
`GC.getTechInfo(-1).setLeadsTo(...)`, i.e. `*m_paTechInfo[-1]` with the bounds assert compiled out: undefined
behaviour at start-up (expect a crash without a message). `NONE` and the empty string also give -1, without the
log line. Unknown names in `Era`, `Advisor`, `Flavors`, `TerrainTrades`, `PrereqGameOption`, `Categories` are
looked up immediately and raise a blocking "XML Error" message box each.

**Evidence.**
* `CvXMLLoadUtilitySet.cpp` 799: `LoadGlobalClassInfo(GC.m_paTechInfo, "CIV4TechInfos", "Technologies",
  L"/Civ4TechInfos/TechInfos/TechInfo", false, &GC.m_TechInfoReplacements);` (798 VoteSource, 800 Feature).
* 1802 core enumeration (`MLFEnumerateFiles(... "xml\\Technologies", "CIV4TechInfos.xml", false)`), 1814 / 1858-1869
  the non-modular branch `loadModControlArray`; name rule `CvXMLLoadUtilitySetMod.cpp` 289-321, module walk 438-447.
* 1610-1629: `if (GC.getInfoTypeForString(szTypeName, true) == -1) { ... aInfos.push_back(...);
  GC.setInfoTypeFromString(szTypeName, uiAppendPosition); }`.
* `CvInfos.cpp` 1570-1571 `SetOptionalVectorWithDelayedResolution(m_piPrereqOrTechs, L"OrPreReqs")` (and And);
  `CvXMLLoadUtility.h` 607-637 (`GC.addDelayedResolution((int*)&(aInfos[j]), szTextVal)`; children are counted and
  walked as ELEMENTS, comments are skipped, 291 / 383-407); `CvXMLLoadUtilitySet.cpp` 887
  `GC.resolveDelayedResolution();` after the last class (EventTriggerInfos, 883).
* `CvGlobals.cpp` 2866-2875 `*(it->first) = getInfoTypeForString(it->second.first);`, 2658-2666 the log line
  `"info type '%s' not found, Current XML file is: %s"` (format confirmed in the live log), `return -1`.
* `CvInfos.cpp` 1843-1854 `GC.getTechInfo(ePrereq).setLeadsTo((TechTypes)iThis);`, `CvGlobals.cpp` 2086-2090
  `FASSERT_BOUNDS(...); return *(m_paTechInfo[eTechNum]);`, called from `CvGlobals.cpp` 3123-3129 /
  `CvXMLLoadUtilitySet.cpp` 960.
* Immediate lookups: `CvInfos.cpp` 1416-1424, 1482, 1494, 1515-1518; `CvXMLLoadUtility.cpp` 229-246 (message box).
* XPath with a NULL namespace resolver: `CvXMLLoadUtility.cpp` 618-637. Not validated: `Val_Auto` + schema
  (57-77, 266) validates only files that carry an XSD location; `Caveman2Cosmos.xsd` does not define techs at all
  (0 matches for "tech"); the live core file uses the same inert `x-schema:` header (also
  `content\r6\ENGINE_FACTS_R6.md` 118-121). The XDR file `Schema\C2C_CIV4TechnologiesSchema.xml` requires only
  `Type` (every other element `minOccurs="0"`), and it is never read.
* `MOD\Assets\Modules` holds no `*TechInfos*` file; `xml.log` of the last run: line 1000
  `LoadCivXml: Read mods\Caveman2Cosmos\Assets\xml\Technologies\CIV4TechInfos.xml`, 1002 `SetGlobalClassInfo
  (/Civ4TechInfos/TechInfos/TechInfo)`.

SAFE: module tech -> core tech and core tech -> module tech references (one resolution pass at the very end).
SAFE: the three `CIV4TechInfos.xml.*.bak` files in the folder are not loaded (name rule).
RISK: any unresolved prerequisite type = undefined behaviour at start; the validator must prove every name.
RISK: an entry without `Type` is still appended as a nameless tech (1554-1575, `shouldHaveType` is false here).
UNVERIFIED: a `*_CIV4TechInfos.xml` module file has never been loaded in this mod (generic code path; test T1).

## 2. Changing existing techs

**Answer.**
(a) *Merge entry* (module entry with an existing `Type`, no `bForceOverwrite`): the NEW object is read, then
`copyNonDefaults(old)` fills what the new one left at its default, then the new object replaces the old one at the
same index. Scalars: a non-default module value wins; 0 / false / empty / NONE inherit the core value (so a merge
cannot set 0, cannot clear `bDisable`, cannot empty a text). `iGridX` / `iGridY`: fine. `Flavors`,
`DomainExtraMoves`, `TerrainTrades`, `CommerceFlexible`, `CommerceModifiers`: per element, non-zero module value
wins. **Prerequisite vectors: always concatenated** - the module's entries first, then ALL of the core's, no
duplicate check; a prerequisite can be added but never removed or replaced. `PrereqBuildings` /
`PrereqOrBuildings`: the module list replaces the core list if it is not empty. **`FirstFreeUnit` /
`FirstFreeProphet` are lost** unless restated: `read` registers a delayed resolution even for the empty string, so
the copy step sees "already set". **`bDCMAirBombTech1` / `bDCMAirBombTech2` are lost** unless restated: they are
read but missing from `copyNonDefaults` (live: `TECH_RADIO`, `TECH_GUIDED_WEAPONS`; they gate air-bomb missions,
`CvUnit.cpp` 25532-25545).
`bForceOverwrite 1`: supported by the generic loader for every class: no `copyNonDefaults`, the module object
replaces the core object at the same index, so the WHOLE entry must be restated. Live use exists for buildings
(P2K), none for techs. There is no pass 2 / pass 3 for techs (`CvTechInfo` has only `read`, `copyNonDefaults`,
`getCheckSum`, `doPostLoadCaching`).
(b) *Core patch*: the engine sees an ordinary core file; every change (replace an OR arrow, drop a redundant AND,
shift a column) is expressed directly.

**Evidence.**
* `CvXMLLoadUtilitySet.cpp` 1583-1584 (`bForceOverwrite`), 1634-1643: `if (!bForceOverwrite)
  { pClassInfo->copyNonDefaults(aInfos[uiExistPosition]); } SAFE_DELETE(aInfos[uiExistPosition])
  aInfos[uiExistPosition] = pClassInfo.release();`.
* `CvXMLLoadUtility.h` 268-283: an omitted optional tag sets the DEFAULT argument (0 / false), not the constructor
  value - so an omitted `iCost` is 0 after `read` (constructor -1, `CvInfos.cpp` 912), and `copyNonDefaults` 1590
  `if (m_iResearchCost == iDefault)` then takes the core cost.
* `CvInfos.cpp` 1577-1752: scalars 1587-1625, lists 1629-1687, `1750-1751
  GC.copyNonDefaultDelayedResolutionVector(m_piPrereqOrTechs, pClassInfo->getPrereqOrTechs());` (and And).
* `CvGlobals.h` 271-294: `aTarget.insert(aTarget.end(), aSource.begin(), aSource.end());`.
* `CvInfos.cpp` 1426-1430 `GetOptionalChildXmlValByName(szTextVal, L"FirstFreeUnit");
  GC.addDelayedResolution((int*)&m_iFirstFreeUnit, szTextVal);` (unconditional) and `CvGlobals.cpp` 2854-2864
  `if (getDelayedResolution(pTypeSelf) == NULL) { ... copy ... }`.
* `CvInfos.cpp` 1468-1469 read `bDCMAirBombTech1/2`; no line for them in 1577-1752.

SAFE: (b) core patch by script - recommended; exact and independent of merge code never used for techs here.
RISK: (a) merge - only for pure additions; restate `FirstFreeUnit`, `FirstFreeProphet`, `bDCMAirBombTech1/2`;
adding to `OrPreReqs` WEAKENS a requirement (any one OR entry suffices), only `AndPreReqs` additions strengthen it.
SAFE: `bForceOverwrite` for a tech, with the entry restated in full (generic code; unused for techs: test first).

## 3. Grid

**Answer.** In the DLL the grid is used in exactly one place, a tooltip heuristic (plot help for a bonus on your own
plot: "latest obsoleting tech" = largest `iGridX`, "closest unlocking tech" = smallest). Research cost, AI value,
score, era logic do not read it. A uniform or monotone shift changes nothing there.

Every reader:
* DLL: `CvInfos.cpp` 1099-1107 (getters), 1466-1467 (read), 1624-1625 (merge); `CyInfoInterface1.cpp` 73-74
  (Python); `CvGameTextMgr.cpp` 9145 / 9147 / 9181 / 9183 (the heuristic, 9123-9200); 17392-17402 sit inside a
  comment block (17388-17412).
* Python, live: `PY\Screens\Advisors\CvTechChooser.py` 253 (extent, era borders), 353 / 359 (cell), 418-419
  (arrows), 623, 737 (benefits only for x > 0), 1111 (scroll to tech), 1126 (last researched = largest x);
  `PY\Screens\Pedia\Pedia.py` 737-738 (chronology order); `PY\Screens\Pedia\PediaUnitCombat.py` 103 (prints a
  unit's tech column number, via `Debug\HelperFunctions.py` 242-262).
* Python, developer tools only (Debug screen): `Debug\HelperFunctions.py`, `Debug\TestCode.py` - among them
  `checkTechCosts` (2806-2812): `aBaseCostList[CvTechInfo.getGridX()]`, a hard-coded list of 161 costs (x 0..160),
  and "end of tree = x of `TECH_FUTURE_TECH`" (507, 3666). The `*.pre-hide-disabled.bak` copies are not loaded.

**Tech chooser geometry** (`CvTechChooser.py`): cell width `wCell = 128 + xRes/6`, column pitch `xCellDist = 72 +
wCell` (225-233), cell height 48 / 56 / 64 + 8 by `yRes` (235-243). Row position `iY = yEmptySpace +
((y0 - 1) * yCellDist) / 2` with `yEmptySpace = (dy - 10 * hCell) / 10` (322-329, 362): **10 rows are hard-coded;
the live tree uses only odd `iGridY` 1..19**; an even value sits half a row lower (overlaps), 21+ falls behind the
bottom bar; nothing scrolls vertically. Columns: no fixed count - panel width `maxX + xCellDist` (133), minimap
scale `(xRes - 100) / (maxX - minX)` (275), minimap cell `max(2, xCellDist * scale - 2)` px (346-348, 367). A tech
with `iGridX < 1` is not drawn (354). Widget names carry the tech index (`iTech * 1000 + i`, 485-488): no limit.
* **OR prerequisites are drawn as arrows, AND prerequisites as mini icons** (403-469). Arrow from the
  prerequisite's right edge: `xDiff = x0 - x1`, `xOff = xDiff * 72 + (xDiff - 1) * wCell - 40` (423-425): for
  `xDiff <= 0` the length is negative. For `xDiff >= 2` the line runs along the prerequisite's row for the first
  half, turns in the MIDDLE (inside the in-between column) and runs along the target's row: it crosses any cell
  there. Live: OR distance 1 x 732, 2 x 90, 3 x 8, 4 x 1; AND distance up to 39.
* AND icons are stacked from the right end of the cell's top row, `sIcon1 + 1` px each (404-410), in front of the
  name label that starts at `sIcon0 + 7 + 20` (680). Live maximum 5 (1 tech), 4 (6 techs).
* Era backdrops and the era jump buttons run from `minEraXPos[era]` to `minEraXPos[era + 1]` (146-189, 245-273):
  eras must be contiguous, increasing column blocks, and the `Era` tag of a tech decides which block it stretches.
  Live: no column holds two eras; each gateway is alone in the first column of its era (19, 32, 41, 50, 61, 71, 86,
  99, 110, 123).
* Hidden: `isDisable() and era >= C2C_ERA_GALACTIC` (101-106). Hidden techs take no cell; the live tree already
  has a shared cell (137, 9): `TECH_KARDASHEV_ASCENSION` and the hidden `TECH_COSMIC_LIFESTYLE`.
* `scroll()` (1147-1151) loops `for i in xrange(self.iNumEras - 1)` and reads `self.backdropPanelPos[i]`, but
  `initForPlayer` (145-167) appends one entry per VISIBLE era only (11 today, loop runs to 12): IndexError at i = 11
  after the panel, the lens and the visible eras were moved. In `update()` the line after the mouse-drag scroll
  (`self.scrolling = Win32.isLMB()`, 943-944) is then skipped. Inferred from the code, not run.

**Other screens that draw techs.** Pedia list (`Pedia.py` 725-764): by era and alphabetical, or "Chronology" =
sorted by (x, y) through a dict keyed `(iX, iY)` (739) - two enabled techs in one cell collide. Pedia page
(`PediaTech.py`): era, cost, requires (AND + OR), leads-to, buildings / units enabled, quote (skipped if empty,
307-311), help text. Splash (`PY\Contrib\TechWindow.py`; `Wide = False` in `UserSettings\TechWindow.ini`):
`screen.setSound(techInfo.getSound())` 127, quote 193, lists of what it enables. Foreign advisor
(`CvForeignAdvisor.py` 221-231), WorldBuilder (`WBTechScreen.py` 110-114, by era), choose-tech popup
(`CvDLLButtonPopup.cpp` 1427-1504), research bar (`CvMainInterface.py` 2172-2216), top-civs count
(`CvTopCivs.py` 91-116). None assumes a tech count or a grid; the lists are in index or adjacency order.

SAFE: shifting `iGridX` of existing techs (no gameplay reader; relative order is what the one heuristic uses).
SAFE: up to 160 visible columns - the unmodified tree drew x 1..160 in this install in July 2026 (before
`isHiddenTech`; pack notes of 2026-07-16/17). Today 137.
UNVERIFIED: more than 160 visible columns (panel wider than ~83,000 px at 1920); also breaks the developer check
`checkTechCosts` (IndexError, Debug screen only) as soon as ANY tech, disabled ones included, has x > 160.
RISK: (x, y) must be unique among enabled techs; OR prerequisite strictly left; `iGridY` odd 1..19; eras contiguous.
UNVERIFIED: the `scroll()` IndexError (pre-existing; check in T4).

## 4. Order

**Answer.** The core file IS sorted by (x, y) today - the only exception is `TECH_DUMMY` (x 0), which is the LAST
entry, index 943. No code needs that order. Loops over all techs are sums, searches by flag or "best value" scans;
there is no early `break` that assumes order, no "first tech of an era", and the AI path search follows
prerequisite lists, not indices. What index order does decide:
* ties: `AI_bestTech` (`CvPlayerAI.cpp` 4055-4098, strict `>`), `getBestEventTech` (`CvPlayer.cpp` 22566-22582),
  cheapest tech to steal (15994-16005) - the lower index wins a tie, so an old tech beats an appended one;
* "first match" scans: first tech with `bIrrigation` (`CvDLLWidgetData.cpp` 2800-2808, tooltip), first with
  `bOpenBordersTrading` (`PY\EntryPoints\CvRandomEventInterface.py` 7031-7035) - only matter if a new tech
  repeats such a flag;
* display order of unsorted lists: the adjacency cache after a load is in index order
  (`CvTeam::cacheAdjacentResearch`, `CvTeam.cpp` 5074-5094), so the choose-tech popup, the research bar and the
  diplomacy "research this" list show appended techs last; WorldBuilder tech lists per era, foreign-advisor trade
  lists, splash "leads to" icons, `getLeadsToTechs` (a `std::set`, `CvInfos.h` 522) likewise.
The tech chooser places cells by grid and pages them in by distance from the scroll position
(`CvTechChooser.py` 953-966); `cacheBenefits` (727-917) fills a list indexed by tech id. Neither cares about order.

SAFE: new techs at the end of the index range while sitting in the middle of the grid - only list order and
tie-breaks differ.

## 5. Saves

**Answer.** Everything indexed by tech is saved through the tagged format with a class map: the save holds the
`Type` string of every tech (`WriteClassMappingTable`), and on load each saved element is routed to the CURRENT
index of its type. Arrays are reset before reading, and a tech that is not in the save is simply never written to:
* team: `m_pabHasTech` false, `m_paiResearchProgress` 0, `m_paiTechCount` 0; no-trade list remapped;
* player: `m_pabResearchingTech` false, `m_paiNationalTechResearchModifier` 0; the research queue is read raw and
  then remapped node by node; `m_eBestResearchTarget` (AI) remapped;
* game: `m_paiTechGameTurnDiscovered` -1 (so "first to discover" bonuses of a new tech are still open),
  `m_abTechCanFoundReligion` preset from the current XML;
* city: per-tech building happiness / health lists remapped.
Not saved, rebuilt: the adjacency cache (`onFinalInitialized` -> `cacheAdjacentResearch` for every living team on
every load), AI tech values and path-length caches. So after loading an old save a new tech N whose prerequisites
are owned is immediately researchable.
Saved as plain numbers and not recomputed: `m_iTechScore`, `m_iTechPower`, assets, the team's counters, the
player's era, and the score scale `m_iMaxTech` / `m_iInitTech` (computed only in `initScoreCalculation` at game
start; each tech counts `1 + era`). In an old save the scale stays at the old total: the tech part of the score
can run slightly past its intended ratio. Cosmetic.
"Recalculate modifiers": on load the saved asset checksum (it covers every tech's values and prerequisite lists)
is compared with the current one; if different the human gets the usual question. A yes re-applies
`processTech` for every OWNED tech. New techs are not owned and prerequisite / grid changes have no modifier, so
the answer does not matter for the weave - unless an existing tech's EFFECT tags are changed.
**The reverse direction is a one-way door:** a bool class array is read with `allowMissing = false`. If a save
says a team HAS a tech, a player is RESEARCHING one, or an AI's remembered research target IS one whose type no
longer exists, `HandleIncompatibleSave` shows "Unreadable Save Game!" and throws. Non-zero research progress on a
missing tech is only a warning. A disabled tech is still a known type and loads normally.

**Evidence.**
* `CvTeam.cpp` 6491 `reset();`, 6580-6584 `WRAPPER_READ_CLASS_ARRAY(wrapper, "CvTeam", REMAPPED_CLASS_TYPE_TECHS,
  GC.getNumTechInfos(), m_paiResearchProgress);` / `m_paiTechCount` / `m_pabHasTech`; 6602-6617; reset values
  336-365.
* `CvPlayer.cpp` 18440 `reset();`, 18789, 19373, queue 18864-18884 (`getNewClassEnumValue(REMAPPED_CLASS_TYPE_TECHS,
  pNode->m_data, true)`; a node of an unknown type is deleted); reset 1190-1223, 1311-1315; `CvPlayerAI.cpp` 20476.
* `CvGame.cpp` 977-1010 (reset; 1008 religion techs), 8325 (`..._ALLOW_MISSING`), 8506, 8251 / 8255 (`m_iMaxTech`,
  `m_iInitTech`), 3822-3877, `CvGameCoreUtils.cpp` 224-227 `return 1 + GC.getTechInfo(eTech).getEra();`,
  score use `PY\CvGameUtils.py` 137-151.
* `CvCity.cpp` 17239-17265.
* `CvTaggedSaveFormatWrapper.cpp` 796-806 (types written), 4181-4202 (read), 3415-3490 (int array: `if (info.m_id
  != -1) { values[info.m_id] = arrayBuffer[i]; }`, missing type with a non-default value ->
  `HandleRecoverableIncompatibleSave`), 3567-3641 (bool array: `if (info.m_id == -1 && arrayBuffer[i] &&
  !allowMissing) { HandleIncompatibleSave(... "Save format is not compatible due to missing class %s" ...) }`),
  4305-4311 (`::MessageBox(NULL, reason, "Unreadable Save Game!", MB_OK); _THROW(...)`); macro
  `CvTaggedSaveFormatWrapper.h` 344 (no allow-missing argument); the single enum `CvPlayerAI.cpp` 20476 goes
  through `getNewClassEnumValue(..., allowMissing = false)` (3343-3368, 1366-1398).
* `CvGame.cpp` 485-510 (`cacheAdjacentResearch` on every load), `CvPlayer.cpp` 15663-15667 (path caches cleared
  every turn).
* `CvInitCore.cpp` 2203-2228 (`if (m_uiSavegameAssetCheckSum != m_uiAssetCheckSum)` -> popup
  `BUTTONPOPUP_MODIFIER_RECALCULATION`), `CvInfos.cpp` 1754-1835 (tech checksum incl. prerequisite lists),
  `CvTeam.cpp` 7673-7783 (7763-7768 `if (isHasTech(iI)) processTech(iI, 1);`).
* Anything not remapped could only be transient data (for example a queued popup's `data1`; not searched
  further); appending keeps every existing index, so it stays right either way. No Python script data stores tech indices
  (searched `RevData.py`, `BugData.py`, `SdToolKit.py`); `CvEventManager.aWonderTuple` is rebuilt from the XML on
  every load (`PY\CvEventManager.py` 570-620).

SAFE: a save made before the new techs existed - they come up "not owned, no progress, never discovered"; indices
may even shift, everything persistent is keyed by type.
RISK: a save in which any team owns or has queued a new tech cannot be loaded once that tech type is gone.
SAFE: the "recalculate modifiers" step is irrelevant for new techs and for prerequisite / grid changes.
UNVERIFIED: no save with a changed tech set has ever been loaded here (rounds 1-6 proved buildings, units, leaders,
civilizations, events) - test T2.

## 6. A team that owns a tech whose new prerequisite it lacks

**Answer.** "Has tech => has its prerequisites" is not an engine invariant and nothing relies on it; the engine
itself creates such states (tech sharing by `updateTechShare`, team merges, start-era grants, civilization free
techs, the revolution / barbarian-civ Python, events, WorldBuilder).
* `canResearch(T)` looks only at T's own two lists. An owned S is never asked about its prerequisites.
* `pushResearch` returns `true` at once for an owned tech and does not descend below it; `constructTechPathSet` /
  `findPathLength` stop at owned techs (length 0). So a later tech that needs S is unaffected by the hole behind S.
* The missing N is an ordinary unowned tech: if its own prerequisites are owned it is in the adjacency cache after
  the load, shows as available in the tree (style "archaic" when its era is below the player's), is offered in the
  popup, can be queued, bulbed by a great person (`getDiscoveryTech` scans the adjacency list), given by events and
  goody huts, and chosen by the AI. Acquiring it raises nothing: the era only moves up
  (`if (player.getCurrentEra() < kTech.getEra())`).
* Trading and stealing check the RECEIVER: `canTradeItem` needs `GET_PLAYER(eWhoTo).canResearch(tech)` (right
  now), `canStealTech` likewise. A team without N cannot be given S; the old owner of S can still trade S to
  someone who has N. Nothing loops or crashes.
* The tree colours each cell by `isHasTech`, then `canResearch(iTech, False, True)`: S "has", N "available".
* `getBestEventTech`, goody techs, free-tech picks (`AI_chooseFreeTech` = `AI_bestTech(1, true)`; the human popup
  lists adjacent techs; `CvNetResearch` with `iDiscover > 0` calls `setHasTech` directly), advanced start
  (`getAdvancedStartTechCost`: removing a tech is refused while an owned tech lists it) - all use `canResearch` on
  the candidate only.
* One real bypass: **the research queue is not re-validated**. `doResearch` adds beakers to the head of the queue
  without calling `canResearch`. A tech T that sits in a human or AI queue when the old save is loaded is still
  researched although T now needs a new N. Result: one more "owns T without N", harmless.
* UX in an old late-game save: every new tech whose prerequisites are old and owned becomes researchable at once.
  The popup (`launchChooseTechPopup`) and the research bar (one 48 px button per adjacent tech, wrapped in rows
  of `width / 50`) list all of them.

**Evidence.** `CvPlayer.cpp` 8386-8426 (canResearch), 14926-14930 (`if (isHasTech(eTech) || isResearchingTech(eTech))
return true;`), 14785-14789, 14829-14833, 15688-15698 (doResearch), 5273-5280, 24387-24398, 22490-22520,
6059-6073 / 6217-6237, 17945-17965; `CvTeam.cpp` 5255-5270 (adjacency update on acquisition), 5276-5293 (era),
5764-5812 (tech share), 818-829 (shareItems); `CvGame.cpp` 1150-1177; `CvMessageData.cpp` 461-486;
`CvGameCoreUtils.cpp` 1074-1100; `CvDLLButtonPopup.cpp` 1456-1500; `PY\Screens\CvMainInterface.py` 2183-2209;
`CvTechChooser.py` 86-99; `PY\Revolution\RevUtils.py` 479-520, `PY\EntryPoints\CvRandomEventInterface.py`
7029-7044 (Python that hands out techs without any prerequisite check).

SAFE: owning S without its new prerequisite N; N can be researched normally afterwards.
RISK: (cosmetic) queued techs slip past a new prerequisite; long popup / several button rows in old saves.
UNVERIFIED: how the choose-tech popup looks with 50-100 entries (exe UI) - look at it in T2.

## 7. Research rules

**canResearch** (`CvPlayer.cpp` 8386-8426): false if owned or `!canEverResearch` (disabled, civ `DisableTechs`,
`PrereqGameOption` off, option No Future for eras after Atomic, `bGlobal` and another team has it, 8359-8383 and
`CvGame.cpp` 11054-11074); false if `PrereqBuildings` / `PrereqOrBuildings` are not met (27267-27304). With
`bRightNow`: **OR list** - if not empty, at least ONE entry must be owned; **AND list** - every entry that
`canEverResearch` must be owned (`if (canEverResearch(ePrereq) && !isHasTech(ePrereq)) return false;`). So a
disabled AND prerequisite is waived here, a disabled OR prerequisite can never be satisfied.
**pushResearch** (14921-15008): refuses if `!canResearch(eTech, false)`; clears the queue if asked (14937-14940);
then pushes EVERY AND prerequisite recursively (`if (!pushResearch(ePreReq)) return false;`) - a disabled AND
prerequisite fails that call, so the tech can never be queued although the tree shows it as available, and the
click has already wiped the queue (the pack's notes of 2026-08-10, "stranded sweep": 6 such techs had made 43
unresearchable); then the OR prerequisite that is owned, else the one with the shortest path; then the tech itself.
No cycle guard.
**Overflow and several techs per turn**: unconditional, there is no option (no "multiple research" setting exists
in the DLL, XML, Config or UserSettings). `setResearchProgress` completes the tech and hands the surplus to
`doMultipleResearch`, which keeps completing the head of the queue while the surplus covers it (humans: only what
is queued; AIs choose again each time; a `bRepeat` tech stops the loop) and stores the rest as overflow for the next
turn. Not capped (int32).
**Cost** (`CvTeam::getResearchCost`, `CvTeam.cpp` 2595-2672):

    cost = iCost * 100
           * TECH_COST_MODIFIER / 100                       (500, XML\GlobalDefines.xml 959-960)
           * GameSpeed.iSpeedPercent / 100                  (Normal 100, Long 200, Epic 300, Marathon 400,
                                                             Snail 600, Eons 800, Eternity 1000, Blitz 50)
           * EraInfo(tech's Era).iResearchPercent / 100     (Prehistoric 100, Ancient 150, Classical 200, Medieval
                                                             250, Renaissance 300, Industrial 350, Atomic 400,
                                                             Information 450, Nanotech 500, Transhuman 550,
                                                             Galactic 600)
           * max(0, TECH_COST_EXTRA_TEAM_MEMBER_MODIFIER * members) / 100     (100, GlobalDefines.xml 802-803)
           modified by iMod percent, then / 100, minimum 1, capped at MAX_INT

`iMod`: option Beeline Stings - for a tech of an era BELOW the team's current era the sum of
`iBeelineStingsTechCostModifier` of the eras in between (Prehistoric 100, 90, 80, 70, 60, 50, 40, 30, 25,
Transhuman 20, Galactic 15); for AI teams REPLACED by `iAIResearchPercent - 100 + iAIPerEraModifier * current era`
(Noble 100 / 0 ... Deity 85 / -3); option Upscaled Costs adds `UPSCALED_RESEARCH_COST_MODIFIER` 40
(`GlobalDefinesAlt.xml` 521). Human, one-member team, no such option, Normal speed: **cost = iCost x 5 x era
percent** (Ancient x 7.5 ... Galactic x 30; the 6,000,000 capstone = 180,000,000). The number of techs and the grid
column do not enter; the tech's own `Era` tag does. `iCost < 0` returns -1 (the tech completes on any progress).
Research rate: `BASE_RESEARCH_RATE` 1 + research commerce, modified per tech by tech diffusion / win-for-losing
when those options are on (`CvPlayer.cpp` 8187-8321).

**Evidence.** As cited, plus `CvTeam.cpp` 4735-4769 (`if (iNewValue >= getResearchCost(eIndex)) { setHasTech(...);
if (!isNPC()) { ...changeOverflowResearch(...doMultipleResearch(...)) } }`), `CvPlayer.cpp` 26925-26968,
15688-15698; era / speed / handicap values read from `XML\GameInfo\CIV4EraInfos.xml`, `CIV4GameSpeedInfo.xml`,
`CIV4HandicapInfo.xml`; `UserSettings\RoMSettings.ini` 228 (`HistoricalAccurateCalendar = False`).

SAFE: OR = any one, AND = all; cost independent of tech count and grid.
RISK: a disabled prerequisite in either list strands the tech (validator: none allowed; live count 0).
RISK: (UX) at the player's research rate (3.25 M per turn per the pack notes) every queued back-filled tech of the
older eras finishes in the same turn - one splash popup each, plus civic popups.

## 8. Tags

`CvTechInfo::read` (`CvInfos.cpp` 1407-1575) after `CvInfoBase::read` (172-183). Every tag is optional for the
loader; an omitted tag takes the default shown. Loader-level tags: `bForceOverwrite`, `DependencyType`,
`AndDependencyTypes`, `OrDependencyTypes` (an entry whose dependency type is not loaded is skipped,
`CvXMLLoadUtility.h` 976-1006), `ReplacementID` / `ReplacementCondition`.

| tag | default | what it does (scope) |
|---|---|---|
| `Type`, `Description`, `Civilopedia`, `Button` | empty | identity, name key, pedia text key, icon path |
| `Help` | empty | free text line appended to the tech's hover help (`CvGameTextMgr.cpp` 17232-17235); 0 live uses |
| `Strategy` | empty | pedia "strategy" paragraph; 0 live uses |
| `bGraphicalOnly` | false | base tag, not used for techs |
| `Advisor` | NONE | advisor glyph in the tree; the recommendation line of the popup (needed, see (c)) |
| `iAIWeight` | 0 | added to the AI's tech value (5381) |
| `iAITradeModifier` | 0 | percent on the AI's trade valuation (`CvTeamAI.cpp` 1380) |
| `iCost` | 0 | base research cost (section 7) |
| `Era` | NONE | era research percent, era advance on acquisition, score value 1 + era, pedia / tree styling |
| `FirstFreeUnit` | NONE | first team in the world to get the tech: that unit in the capital (`CvTeam.cpp` 5453-5465) |
| `FirstFreeProphet` | NONE | same, only with option Divine Prophets (5467-5480) |
| `iFirstFreeTechs` | 0 | first team: that many free techs of its choice (5482-5519); live: the gateways and Liberalism |
| `iFeatureProductionModifier` | 0 | percent on production from clearing features (player) |
| `iWorkerSpeedModifier` | 0 | percent worker speed (player) |
| `iMaintenanceModifier`, `iDistanceMaintenanceModifier`, `iNumCitiesMaintenanceModifier`, `iCoastalDistanceMaintenanceModifier` | 0 | percent on those maintenance parts (player); 0 live uses |
| `iTradeRoutes` | 0 | trade routes per city (player) |
| `iHealth`, `iHappiness` | 0 | health / happiness in every city (player) |
| `iAsset`, `iPower` | 0 | added to the player's assets / tech power ratings (`CvPlayer.cpp` 30747-30748) |
| `iInflationModifier` | 0 | player tech inflation (30750); 0 live uses |
| `CommerceModifiers` | none | positional list (gold, research, culture, espionage): percent commerce, all cities (30757-30760); 0 live uses |
| `bRepeat` | false | repeatable (future tech style) |
| `bTrade` | false | can be traded at all (`CvPlayer.cpp` 5274) |
| `bDisable` | false | never researchable; not granted by a late start |
| `bGoodyTech` | false | can come from a goody hut |
| `bGlobal` | false | only ONE team in the world can ever research it (religion techs); NPCs never |
| `bLanguage` | false | sets the owner's "has language" flag (heritage); never unset |
| `bExtraWaterSeeFrom`, `bMapCentering`, `bMapVisible`, `bMapTrading`, `bTechTrading`, `bGoldTrading`, `bOpenBordersTrading`, `bDefensivePactTrading`, `bPermanentAllianceTrading`, `bVassalTrading`, `bEmbassyTrading`, `bBridgeBuilding`, `bIrrigation`, `bIgnoreIrrigation`, `bWaterWork`, `bRiverTrade`, `bCanPassPeaks`, `bMoveFastPeaks`, `bCanFoundOnPeaks`, `bRebaseAnywhere`, `bAllowsDesertFarming` | false | team abilities, counted in `CvTeam::processTech` (`CvTeam.cpp` 5905-6070); `bMapVisible` reveals the whole map |
| `iGlobalTradeModifier`, `iGlobalForeignTradeModifier`, `iTradeMissionModifier`, `iCorporationRevenueModifier`, `iCorporationMaintenanceModifier` | 0 | team percent on trade-route yield / foreign routes / trade missions / corporation income / corporation upkeep (5957-5980) |
| `DomainExtraMoves` | none | pairs `DomainType` + `iExtraMoves`: moves for that domain (team) |
| `CommerceFlexible` | none | positional `bFlexible` list: unlocks that commerce slider (team) |
| `TerrainTrades` | none | pairs `TerrainType` + `bTerrainTrade`: trade across that terrain (team) |
| `Flavors` | none | pairs `FlavorType` + `iFlavor` (live 1..10): AI value, great-person bulb target, event tech choice. `FLAVOR_MILITARY` above 3 makes an AI preparing war refuse to trade the tech (file comment) |
| `Quote`, `Sound`, `SoundMP` | empty | splash quote key; splash / pedia sound; message sound when the splash is off or in multiplayer (`CvTeam.cpp` 5121-5135) |
| `PrereqGameOption` | NONE | researchable only with that game option; 0 live uses |
| `PrereqBuildings`, `PrereqOrBuildings` | none | `BuildingType` + `iNumBuildingNeeded`: the PLAYER must own that many (all / any one) to research; shown red until then; live: `PrereqOrBuildings` on 2 dead-end techs, `PrereqBuildings` 0 |
| `OrPreReqs`, `AndPreReqs` | none | children read by position (tag name `PrereqTech` by convention) |
| `iGridX`, `iGridY` | 0 | tree cell |
| `bDCMAirBombTech1`, `bDCMAirBombTech2` | false | unlock air-bomb mission tiers (`CvUnit.cpp` 25532-25545) |
| `FreeSpecialistCounts` | none | **dead**: shown in the help ("free specialist in all cities") and valued by the AI, never applied (only `CvGameTextMgr.cpp` 16855 and `CvPlayerAI.cpp` 4647 read it); live on `TECH_DERIVATIVES` |
| `bEnableDarkAges` | false | **dead**: no reader |
| `Categories` | none | read (1572); no gameplay reader found; 0 live uses |

There is no population, city-limit, `OriginalPrereqTech` or corporation-count tag on techs. Schema: the tech file's
`x-schema:` header is inert; the XDR file behind it requires only `Type` and is never read (section 1).

**Empty or omitted `Quote` / `Sound` / `SoundMP`.** DLL: `getQuote()` is `gDLL->getText(key)` with an assert that
is compiled out (`CvInfos.cpp` 1214-1219); `getSound()` / `getSoundMP()` return the (possibly empty) string. Pedia
page: an empty quote is skipped (`PediaTech.py` 307-311); clicking the tech icon calls
`CyAudioGame().Play2DSound(szSound)` (`Pedia.py` 1786-1787). Splash: `screen.setSound(techInfo.getSound())`
(`TechWindow.py` 127) and the quote text unconditionally (193-199). Message: `AddDLLMessage(..., bSound ?
getSoundMP() : NULL, ...)` (`CvTeam.cpp` 5127-5135).

SAFE: every tag above with the live shape; unknown tags are ignored (read by name, file not validated).
UNVERIFIED: an EMPTY `Sound` / `SoundMP` passed to the exe (`setSound("")`, `Play2DSound("")`, message sound "") -
all 943 live techs set both; use `AS2D_TECH_GENERIC`.
RISK: do not use `FreeSpecialistCounts` (promises an effect that never comes).

## 9. What a tech can carry

**Cell icons** (`CvTechChooser.cacheBenefits`, 727-917, built once at start for all techs; drawn 471-582) in this
order: from the tech itself `FirstFreeUnit`, trade routes, health, happiness, free tech, water sight, map centering,
map visible, map / tech / gold trading, open borders, defensive pact, permanent alliance, vassal, irrigation, ignore
irrigation, water work, domain moves, commerce flexible, terrain trade, river trade, feature production, worker
speed; then route movement changes (`TechMovementChanges`), improvement `TechYieldChanges`, units (primary
`PrereqTech` only), buildings (primary `PrereqTech` = unlock; `ObsoleteTech` = red cross), special buildings
(`TechPrereq`, `ObsoleteTech`), bonuses (`TechReveal`, `TechObsolete`; not `TechCityTrade`), promotions
(`TechPrereq`), builds (`PrereqTech`, else feature techs), civics (`TechPrereq`), projects, processes, religions,
corporations. **Shown at most `iMaxElements = (wCell - sIcon0 - 8) / (sIcon0 / 2 + 1)` icons** (344, 476-478): 11 at
1920x1080, 1600x900 and 1366x768, 14 at 2560 wide; the rest are dropped silently. Estimate from the XML (first-level
unit / building / promotion / bonus / build / civic / project tags): median 8 items per live tech, 263 of 824 above
11, maximum 165. Not shown as icons: bridge building, embassy, peaks, the trade / inflation / corporation
percentages, commerce modifiers, heritage, extra prerequisite lists of units and buildings.

**Hover help, pedia "special" panel, splash** (`CvGameTextMgr::setTechHelp`, 16640-17352) list everything: obsolete
buildings / bonuses / special buildings, all the tech's own effects, improvement upgrades, builds, building
tech-dependent yield / commerce changes and modifiers (`TechYieldChanges`, `TechCommerceChanges`, ...), building
tech happiness / health / specialist changes, specialist tech happiness / health, bonus reveal, civics, units
(primary and extra tech lists), heritages (`PrereqTech`), buildings (primary and extra), projects, processes,
religions, corporations, promotions unlocked and obsoleted, "leads to", the `Help` text, building requirements,
cost / turns, "great person can discover", era advance.

**Pedia page** (`PediaTech.py`): buildings and projects enabled (also through `ConstructCondition` GOM techs),
units enabled (also `TrainCondition`), requires, leads to.

SAFE: any of these classes may name a new tech (they load after techs; references by type string).

## 10. Hard-coded tech lists

Searched `PY`, `MOD\Assets\Config`, `XML` and `MOD\UserSettings` for tech type names and tech counts.
* By NAME (unaffected by adding or re-ordering; would only break if a tech were removed or renamed):
  `PY\CvEventManager.py` 292-296, 305, 328 (Satellites, Stargazing, Astrology, Astronomy, Realism, Smart Dust,
  Gathering); `PY\DancingHoskuld\Partisan.py` 71-190 (13 techs); `PY\Revolution\RevDefs.py` 21-24 (Nationalism,
  Liberalism, Scientific Method); `PY\Screens\Pedia\PediaTech.py` 315-317 (Colonialism, Steam Power: extra text);
  `PY\EntryPoints\CvRandomEventInterface.py` (28 techs in event conditions); `PY\Screens\Debug\TestCode.py` 507,
  3666 (`TECH_FUTURE_TECH`); DLL `CvPlayerAI.cpp` 15323-15324 (Liberalism, Scientific Method), `CvUnit.cpp`
  37974-37986 via defines `STARSIGN_TECH_START / BOOST / NERF / END` (`XML\GlobalDefinesAlt.xml` 529-542).
* By COUNT / position: only the developer list `aBaseCostList` (161 entries) in `TestCode.py` 2807.
* None in `Config\*.xml` or `UserSettings\*`. The BUG option "GP Tech Prefs" is an orphaned checkbox (no code
  reads it; no `TechPrefs` module in this mod). No scenario file lists `Tech=` lines.
* By ERA: event "Classic Literature" grants a random researchable ANCIENT tech
  (`CvRandomEventInterface.py` 1966-1991) - new Ancient techs join that pool.
* Civilization XML: only `CIVILIZATION_NPC_NEANDERTHAL` has `FreeTechs` (Cave Dwelling, Gathering, Nomadism,
  Scavenging, Language) and `DisableTechs` (`TECH_SEDENTARY_LIFESTYLE`). A new tech woven in front of one of the five
  leaves that NPC team owning it without the new prerequisite (tolerated, section 6).
* WorldBuilder lists techs per era in index order; advanced start buys any tech that `canResearch` allows.

**Python on tech acquired**: `CvEventManager.onTechAcquired` (`PY\CvEventManager.py` 2127-2256): splash popup for
the active player if `bAnnounce` and splash not disabled; minor-civ rule; free Gatherer on `TECH_GATHERING`; the
obsolete-tech list of Python wonders (rebuilt from XML at load, 570-620); Nazca Lines "first tech of a new era".
`autologEventManager.onTechAcquired` (`PY\Contrib\autologEventManager.py` 741-763): log line. Both use only the
index and `GC.getTechInfo(iTech)`. Era change: popup `showEraMovie` (`CvPlayer.cpp` 12661-12673,
`PY\Screens\CvEraMovieScreen.py`, one picture per era index).

SAFE: nothing misbehaves for an unknown new tech.

## 11. Era

**Answer.** A player's era is a stored value that only moves up: when a team acquires a tech, every member whose
era is below the tech's `Era` is set to it (`CvTeam.cpp` 5276-5293 -> `CvPlayer::setCurrentEra`, `CvPlayer.cpp`
12600-12676: graphics, heritage commerce, free specialists per era, era movie). The game's era is the average of
the players' eras, the highest era their maximum (`CvGame.cpp` 3217-3251). More techs per era change neither.
**Gateways (checked on the live XML with forced-ancestor sets: AND = all, OR = intersection):** every enabled
non-gateway tech of Ancient ... Galactic has its era's gateway as a forced ancestor (0 exceptions among 716 techs),
each gateway forces the previous one, and no tech sits at or left of its gateway's column. So a new tech that lists
any non-gateway tech of era E in `AndPreReqs`, or as its ONLY OR entry, cannot be researched before E's gateway.
It is NOT forced when the era-E tech is merely one of several OR alternatives. The same check must be run on the
staged tree: a tech TAGGED era E must itself have gateway(E) as a forced ancestor, otherwise it can be researched
from the previous era and then pulls the owner into era E.
**Late start**: `CvGame::initFreeState` gives every living non-animal team ALL techs with `Era < start era` that
are not disabled - purely by the era tag, no prerequisite logic - plus the civilization's `FreeTechs`. New techs of
earlier eras are granted automatically.
**Other era-keyed things**: the era research percent (section 7); the AI research window (`getEra() <= current
era + 1`, `CvPlayerAI.cpp` 4063); score value `1 + era`; the tree's era blocks (section 3); Beeline Stings
(section 7); the first-discoverer free tech of each gateway (more cheap choices); the "historically accurate
calendar" modder option, which derives the date from the share of each era's research COST that players own
(`CvGameCoreUtils.cpp` 3816-3877, 3889-3919, `CvDate.cpp` 214-223) - **off in this install**
(`UserSettings\RoMSettings.ini` 228); with it on, new techs lower every finished era's share (the date never
moves back, it would stall).

**Evidence.** As cited; `CvGame.cpp` 1150-1177 (`if (tech.getEra() < iStartEra && !tech.isDisable() && ...)
setHasTech(...)`); gateway output of `r7_tech_facts.py`.

SAFE: more techs per era; late starts.
RISK: a new tech whose `Era` is later than what its prerequisites force = early era jump.

## 12. AI

`AI_chooseResearch` (`CvPlayerAI.cpp` 6338-6369) runs whenever an AI has no research: `AI_bestTech(3)`, then
`pushResearch` of the returned tech. `AI_bestTech` (3964-4132) scans ALL techs in index order that are unowned, can
ever be researched, have their own building requirement met and have `Era <= current era + 1`. For each it takes
the shortest prerequisite path
(`findPathLength`, counting unowned techs). Normal pass: paths of at most 3 techs; the value of a target is the sum
of the cached values of every tech on its path divided by a cost factor, at least 1
(`techPathValuePerUnitCost`, 4291-4338). In 7 of 8 decisions a second "beeline" pass also looks 4..21 techs ahead
at targets whose `value * 100 / iCost` beats the best so far (4073-4082 - this is the division by the raw XML
`iCost`). The winner's path is walked and the first tech that can be researched NOW is returned (`findStartTech`,
4381-4393); a beeline target is remembered across turns (4022-4042).
A tech's value (`AI_techValue`, 4434-5453) is the sum of fixed amounts for its abilities (trading flags, map
flags, irrigation, bridges ...), trade routes, health, worker speed, domain moves, improvement and build values,
bonus reveals, **unit and building values** (`AI_techUnitValue`, `AI_techBuildingValue`, + a random wonder bonus),
+1000 per project, processes, civics (+200 and the gain over the current civic), religion / corporation / free
unit / free tech chances, **`iAIWeight`**, and - only if the sum so far is positive - `AI flavor x tech flavor x
20` (5381-5389); x 0.1 for repeat techs; +-10 percent random; **never below 1** (5450).

Can a mandatory tech with modest unlocks stall an AI? No permanent stall: every candidate is worth at least 1, so
while anything is researchable something is chosen, and a cheap old tech has a small cost divisor. A low-value
prerequisite N is researched as the start of any path to a better tech within 3 steps (21 when beelining), or last
among the open techs. Three real risks: (1) `Flavors` alone give NO value - a tech that unlocks nothing and has no
`iAIWeight` is worth exactly 1; give every new tech a real unlock or an `iAIWeight`. (2) If the best target's path
has no tech researchable now (a building-gated tech below it; the same for a disabled or cyclic prerequisite),
`AI_bestTech` returns `NO_TECH` although other techs are open, stores the target in `m_eBestResearchTarget`, and on
every later call returns the start of that same path again without re-evaluating (4022-4042): the AI banks its
beakers as overflow and researches nothing until the building exists. A building-gated tech is itself no
candidate while the building is missing (`canResearch(x, false)` includes the building test), so it is harmless
as a dead end - the two live cases, Waterproof Concrete and Lead Glass, are dead ends. Never put
`PrereqBuildings` / `PrereqOrBuildings` on a tech that another tech requires. (3) Path
enumeration (`constructTechPathSet`, `CvPlayer.cpp` 14780-14819, source comment "can cause a ... huge amount of
paths ... if there are lots of OR") copies the path for every extra OR alternative, for every candidate, every
decision: with the live tree (820 of 824 techs have at most one OR entry) this is trivial; many 2-way OR lists
would grow it exponentially.

SAFE: mandatory low-value techs (delayed at worst).
RISK: `iCost` 0 (crash); a building-gated tech with dependants (lasting AI stall); many multi-entry OR lists (turn
time).

## 13. Anything else

* **No fixed limits**: tech arrays are allocated with `GC.getNumTechInfos()` everywhere (teams, players, game,
  building / improvement / route / civilization infos, all read after the tech files); indices are `int`, in three
  places `short` (`m_vNoTradeTech`, two city lists: limit 32,767); no `MAX_TECH` constant, no bitfield. The exe
  never sees tech infos (only two stub cache functions are exported, `CvGlobals.h` 2192 / 2206). 944 plus 120-150
  new techs crosses nothing.
* **Cycles**: `canResearch` is never satisfied for techs in a cycle (silent dead end). `constructTechPathSet`
  guards against revisits (14785), but `pushResearch` recurses into AND / OR prerequisites BEFORE it marks the tech
  as queued (14943-14996): a cycle is infinite recursion = stack overflow when the tech is clicked, set by an AI or
  by Python. The live tree is a DAG (checked). The validator must check the staged tree.
* **Same Type twice** (inside one file or in two files) is a silent merge: prerequisite lists are concatenated.
* **Unlimited "first" bonuses**: `FirstFreeUnit`, `iFirstFreeTechs` of a back-filled tech go to whoever researches
  it first in an old game - normally the human.
* **Great people**: `getDiscoveryTech` picks among the adjacent techs by flavor match; cheap back-filled techs
  become bulb targets (the surplus is kept as overflow).
* **Score scale** in old saves is stale (section 5). **Asset checksum** changes -> the usual recalculation
  question on load.
* **Assert-free build**: none of the `FAssert` checks quoted in the source protect the installed game; an index of
  -1 is used as is.
* `TECH_DUMMY` (index 943, disabled, x 0) is the mod's "never" prerequisite for some builds / improvements /
  promotions; keep it and its x 0.

RISK: cycles and duplicate types - validator items.
SAFE: tech count and index range.

---

## Appendix - the live tree (`r7_tech_facts.py`, core XML of 2026-11-14)

* 944 techs: 824 enabled, 120 disabled (all Cosmic / Transcendent / Future + 15 Galactic + `TECH_DUMMY`).
* `iGridX`: enabled 1..137 (column 136 empty), all techs up to 160. `iGridY`: 1, 3, ... 19 only. At most 10 techs
  per column. No duplicate cell among enabled techs.
* Era blocks (columns): Prehistoric 1-18 (98 techs), Ancient 19-31 (94), Classical 32-40 (59), Medieval 41-49 (54),
  Renaissance 50-60 (59), Industrial 61-70 (67), Atomic 71-85 (102), Information 86-98 (79), Nanotech 99-109 (85),
  Transhuman 110-122 (76), Galactic 123-137 (51 enabled).
* `iCost` per column: 3 (x 1) ... 60 (x 18), 74 (x 19) ... 348, 401 ... 904, 1040 ... 1960, 2208 ... 4174,
  4925 ... 7718, 9094 ... 16099, 19246 ... 29220, 35299 ... 49574, 61449 ... 93709, 122420 ... 186934 (x 135),
  6,000,000 (x 137).
* OR list sizes: 0 x 3 (the three roots), 1 x 817, 2 x 1, 3 x 2, 6 x 1 (`TECH_ANIMAL_RIDING` and the Nanotech,
  Transhuman, Galactic gateways). AND list sizes: 0 x 265, 1 x 348, 2 x 165, 3 x 39, 4 x 6, 5 x 1.
* No enabled tech has a disabled prerequisite; no cycle; no enabled tech without `iCost`, `Advisor`, `Quote`,
  `Sound`, `SoundMP`, `Button`.
* Tag use (of 944): `Type`, `Description`, `Civilopedia`, `Era`, `Button` 944; `Advisor`, `iCost`, `iAsset`,
  `iGridX`, `iGridY`, `Quote`, `Sound`, `SoundMP` 943; `OrPreReqs` 940; `Flavors` 937; `bTrade` 911; `AndPreReqs`
  670; `iPower` 388; `iAITradeModifier` 268; `bGoodyTech` 163; `bDisable` 120; `FirstFreeUnit` 32;
  `FirstFreeProphet` 30; `bGlobal` 29; `iWorkerSpeedModifier` 19; `iAIWeight` 14; `iFirstFreeTechs` 13; `iHealth`
  12; `DomainExtraMoves` 12; `iHappiness` 8; `iTradeRoutes` 5; `TerrainTrades` 4; everything else at most 2.
  `Help`, `Strategy`, `Categories`, `PrereqBuildings`, `PrereqGameOption`: 0.
* Advisors: ECONOMY 294, MILITARY 197, SCIENCE 182, CULTURE 125, GROWTH 95, RELIGION 50. Flavors used:
  MILITARY, SCIENCE, GROWTH, PRODUCTION, CULTURE, GOLD, RELIGION, ESPIONAGE; 2-5 per tech is typical.
