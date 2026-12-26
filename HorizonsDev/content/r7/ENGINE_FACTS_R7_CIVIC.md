# Engine facts for round 7 - CIVICS

Read-only research, 2026-11-14. I ran nothing in the game; every claim cites the file and line I read. Two facts
come from logs of earlier bench runs and are named as such (module civic file loaded; AI civic ratings on the save).
Paths: `Sources\` = `HorizonsDev\engine\c2c\Sources\`; `Python\` = `Assets\Python\`; core civics =
`Assets\XML\Civilizations\CIV4CivicInfos.xml` (183 civics) and `CIV4CivicOptionInfos.xml` (15 options).
Helper: `content\r7\civic_census.py [out.txt]` dumps every live civic, tag use counts and per-era values.
Verdict lines start with `SAFE:`, `RISK:` or `UNVERIFIED:` (= true by the source, not yet seen in the game).

---------------------------------------------------------------------------------------------------------------

## Recommendations

### (a) Tag whitelist for civic authors

Use only these. "Live" = number of the 183 live civics that use the tag (a tag with 0 live uses is untested in this
mod). "AI" = whether `AI_civicValue` counts it. All percent tags are ADDITIVE points on a stack that is already
several hundred points late in the game (`CvCity.cpp:11096-11129`, `11844-11870`) and they never touch flat
"extra" yields - so +5 means less and less. Positive maintenance numbers make things WORSE.

| Tag | What it really does (scope: every city of the player unless said) | Sane range (early / middle / late) | AI | Live |
|---|---|---|---|---|
| `Upkeep` | gold per turn, see section 3; omit the tag = no upkeep | LOW / MEDIUM-HIGH / HIGH-EXTREME | yes (-0.8 x gold) | 161 |
| `iAnarchyLength` | weight in the anarchy formula; 0 = free switch | 1 / 1-2 / 1-3 | cost side only | 112 |
| `YieldModifiers` (food, production, commerce) | points on the city percent yield modifier | 1-4 / 2-6 / 3-10 (production up to 20) | yes | 114 |
| `CapitalYieldModifiers` | same, capital only | 1-5 / 3-5 / 5-15 | scales with the capital's own yield - huge for a megacity capital | 20 |
| `TradeYieldModifiers` | percent on trade-route yield | 1-4 / 2-5 / 5-10 | yes | 62 |
| `CommerceModifiers` (gold, research, culture, espionage) | points on the city percent commerce modifier | 1-5 / 1-7 / 3-10 (one line up to 25); trade-off lines -2..-20 | yes | 154 |
| `CapitalCommerceModifiers` | same, capital only | 2-5 / 3-5 / 5-10 | almost none | 75 |
| `iDistanceMaintenanceModifier`, `iNumCitiesMaintenanceModifier` | points on that maintenance; + is a COST | +5..+20 typical; a bonus is -5..-15 | yes | 81 / 92 |
| `iHomeAreaMaintenanceModifier`, `iOtherAreaMaintenanceModifier` | same per area | +1..+5 / +3..+10 / +5..+20 | NO | 68 / 70 |
| `iCorporationMaintenanceModifier` | corporation maintenance (and corporate taxes) | -50..+30 | yes | 50 |
| `iCivicHappiness` | +N happy faces | -2..+3 (late up to +8) | only if cities need it | 53 |
| `iExtraHealth` | +N health | -2..+3 | only if cities need it | 40 |
| `iWarWearinessModifier` | percent on war weariness | -20..+20 (late -50..+100) | yes | 47 |
| `BuildingHappinessChanges`, `BuildingHealthChanges` | +N per named building in each city that has it | 1-3 (max 5 / 10) | happy yes, health yes | 49 / 15 |
| `BuildingProductionModifiers` | percent production when building that building | 5-20 | flat 0.4 per point | 22 |
| `UnitProductionModifiers`, `UnitCombatProductionModifiers` | percent production for that unit / combat class | 10-20 | flat | 6 / 10 |
| `iMilitaryProductionModifier` | percent production of military units | 5-20 | yes | 35 |
| `iFreeExperience` | XP for new units | 1-2 / 3-7 / 3-10 | yes | 19 |
| `iGreatPeopleRateModifier`, `iGreatGeneralRateModifier` | percent | 5-25 / 5-35 | yes | 30 / 24 |
| `iWorkerSpeedModifier`, `iImprovementUpgradeRateModifier` | percent | 5-20 (late to 40) / 3-20 | yes | 37 / 18 |
| `iTradeRoutes` | extra trade routes per city | 1 (late 2) | yes | 24 |
| `iForeignTradeRouteModifier` | percent on foreign routes | 5-20 (late 30-35) | NO | 10 |
| `iPopulationgrowthratepercentage` | percent of food needed to grow: NEGATIVE = faster. Must stay above -100 | -5..-25 good, +10..+50 penalty | yes | 24 |
| `iFreeUnitUpkeepMilitaryPopPercent`, `...CivilianPopPercent` | free unit upkeep per 100 citizens | 10-45 | yes | 23 / 4 |
| `iInflation` | points on the inflation rate | -10..+20; prefer 0 | dominant for big empires (trap 10) | 13 |
| `Hurrys` | allows a hurry type (HURRY_GOLD ...) | - | yes | 21 |
| `SpecialistValids` | unlimited slots of that specialist | - | weak | 18 |
| `FreeSpecialistCounts`, `iFreeSpecialist` | N free specialists (of a type / any) per city | 1-2 (max 4) | 12 x cities each | 8 / 5 |
| `SpecialistExtraCommerces` | flat commerce per specialist | 1 (max 5) | yes | 10 |
| `SpecialistCommercePercentChanges` | percent of one specialist type's commerce | 25-100 (max 200) | weak | 12 |
| `ImprovementYieldChanges` | +yield on every such improvement | 1 (max 3) | yes | 19 |
| `iStateReligionHappiness`, `iNonStateReligionHappiness`, `iStateReligion...` family, `bStateReligion`, `bNoNonStateReligionSpread` | as in BtS | 1-3 / 5-20 | yes | 5-15 each |
| `iLargestCityHappiness`, `iHappyPerMilitaryUnit` | happy in the largest cities / per garrison unit | -2..+2 / -1..+1 | yes | 13 / 4 |
| `iCivicPercentAnger` | share of the POPULATION made angry (20 = 20 % of citizens; negative = calmer) | -25..+20 | yes | 11 |
| `iNationalCaptureProbabilityModifier`, `iNationalCaptureResistanceModifier` | percent | -30..+30 (late to 100) | NO | 38 / 44 |
| `bNoForeignTrade`, `bNoCorporations`, `bNoForeignCorporations`, `iMaxConscript` (2-7), `bUpgradeAnywhere`, `iExpInBorderModifier` | as in BtS | - | yes | 3-9 each |
| `PropertyManipulators` | live form only: `PROPERTYSOURCE_CONSTANT` / `GAMEOBJECT_CITY` / `RELATION_ASSOCIATED` / `iAmountPerTurn` = change per turn in every city | crime -2..-10 (late -25); education +2..+7 (late +12..+25); disease -2..-4; air / water pollution +2..+5 early, -5..-25 mid, -15..-50 late | **NO - invisible** | 45 |
| `CivicAttitudeChanges` | AI attitude of the owner toward players running the named civic | -3..+5 | weak | 21 |
| `iAttitudeShareMod` | AI attitude when both run this same civic | -1..+1 | yes | 7 |
| `Flavors` | AI liking: leader flavour x value, added to the civic's value | 0-10 per flavour | yes | 50 |
| `iAIWeight` | adds weight x number of cities to the AI's value | 0; use 2-10 to make a property-only civic attractive | yes | 0 |
| `WeLoveTheKing` | text key of the city celebration message | - | - | 12 |
| `iRevIdxLocal` (-3..+5), `iRevIdxNational` (-3..+3), `iRevIdxSwitchTo` (-200..+100), `iRevDemocracyLevel`, `iRevLaborFreedom`, `iRevReligiousFreedom`, `iRevEnvironmentalProtection`, `bCanDoElection`, `bCommunism` | only with the Revolution game option, which is OFF in the user's save; the flags also steer DynamicCivNames wording | copy a similar live civic | Rev only | 7-74 |

Do NOT use: `iLandmarkHappiness`, `iCorporationSpreadRate`, `iEnslavementChance`, `iFreedomFighterChange`,
`bFreedomFighter`, `Categories`, `fRevIdxDistanceMod` (dead, section 2); `iCityLimit` / `iCityOverLimitUnhappy`
(with the Overexpansion option a civic whose limit is below the owner's city count cannot be adopted and is
dropped by `verifyCivics`; the option is off in the user's save, a new game may have it); `bMilitaryFoodProduction`
(trap 10); `bPolicy`, `BonusMintedPercents`, `BonusCommerceModifiers`, `BuildingCommerceChanges`,
`TerrainYieldChanges`, `ImprovementHappinessChanges`, `ImprovementHealthPercentChanges`,
`SpecialistYieldPercentChanges`, `iReligionSpreadRate`, `iDistantUnitSupportCostModifier`,
`bNoUnhealthyPopulation`, `bBuildingOnlyHealthy`, `bAllReligionsActive`, `bBansNonStateReligions` (no live civic
uses them: untested here). Megacity caution: `iCivicPercentAnger` scales with population (20 = 60 angry faces in a
300-citizen orbital).

### (b) SAFE XML template - a new civic in an existing category

File `Assets\Modules\Horizons\Horizons_<BATCH>_CIV4CivicInfos.xml`. The header is the XDR kind, so the file is NOT
validated: tag order is free and every tag except `Type` and `CivicOptionType` may be omitted (missing = 0 /
false / none). Keep the live order below so diffs stay readable. Lists are positional pairs: type first, value second.

```xml
<?xml version='1.0' encoding='UTF-8'?>
<Civ4CivicInfos xmlns="x-schema:../../XML/Schema/C2C_CIV4GameInfoSchema.xml">
	<CivicInfos>
		<CivicInfo>
			<CivicOptionType>CIVICOPTION_ECONOMY</CivicOptionType>            <!-- REQUIRED, an existing option -->
			<Type>CIVIC_HZ_EXAMPLE</Type>                                     <!-- new, unique -->
			<Description>TXT_KEY_CIVIC_HZ_EXAMPLE</Description>
			<Civilopedia>TXT_KEY_CIVIC_HZ_EXAMPLE_PEDIA</Civilopedia>
			<Strategy>TXT_KEY_CIVIC_HZ_EXAMPLE_STRATEGY</Strategy>            <!-- shown on the civics screen and in the popup -->
			<Button>art/Interface/buttons/civics/hz/example.dds</Button>
			<TechPrereq>TECH_EXISTING_OR_MODULE_TECH</TechPrereq>             <!-- REQUIRED in an existing category; must resolve -->
			<iAnarchyLength>1</iAnarchyLength>
			<Upkeep>UPKEEP_MEDIUM</Upkeep>
			<iNumCitiesMaintenanceModifier>10</iNumCitiesMaintenanceModifier> <!-- + = cost -->
			<iCivicHappiness>1</iCivicHappiness>
			<iTradeRoutes>1</iTradeRoutes>
			<YieldModifiers><iYield>0</iYield><iYield>3</iYield><iYield>2</iYield></YieldModifiers>
			<CommerceModifiers><iCommerce>3</iCommerce><iCommerce>2</iCommerce><iCommerce>0</iCommerce><iCommerce>0</iCommerce></CommerceModifiers>
			<Hurrys><Hurry><HurryType>HURRY_GOLD</HurryType><bHurry>1</bHurry></Hurry></Hurrys>
			<BuildingHappinessChanges>
				<BuildingHappinessChange><BuildingType>BUILDING_EMPORIUM</BuildingType><iHappinessChange>1</iHappinessChange></BuildingHappinessChange>
			</BuildingHappinessChanges>
			<iRevIdxNational>-1</iRevIdxNational>
			<iRevIdxSwitchTo>-10</iRevIdxSwitchTo>
			<BuildingProductionModifiers>                                     <!-- names MUST exist: no error is shown, see trap 5 -->
				<BuildingProductionModifier><BuildingType>BUILDING_EMPORIUM</BuildingType><iProductionModifier>20</iProductionModifier></BuildingProductionModifier>
			</BuildingProductionModifiers>
			<PropertyManipulators>
				<PropertySource>
					<PropertySourceType>PROPERTYSOURCE_CONSTANT</PropertySourceType>
					<PropertyType>PROPERTY_CRIME</PropertyType>
					<GameObjectType>GAMEOBJECT_CITY</GameObjectType>
					<RelationType>RELATION_ASSOCIATED</RelationType>
					<iAmountPerTurn>-3</iAmountPerTurn>
				</PropertySource>
			</PropertyManipulators>
			<Flavors>
				<Flavor><FlavorType>FLAVOR_GOLD</FlavorType><iFlavor>3</iFlavor></Flavor>
				<Flavor><FlavorType>FLAVOR_GROWTH</FlavorType><iFlavor>2</iFlavor></Flavor>
			</Flavors>
		</CivicInfo>
	</CivicInfos>
</Civ4CivicInfos>
```

Rules: one entry per NEW `Type` only - never an entry whose `Type` is a live civic (trap 6). Other list forms
(`SpecialistValids`, `FreeSpecialistCounts`, `ImprovementYieldChanges`, `SpecialistCommercePercentChanges`,
`UnitProductionModifiers`, `CivicAttitudeChanges`): copy the shape from `CIV4CivicInfos.xml:480-485, 1676-1680,
3013-3021, 925-935, 656-665, 666-672`. Yield order food / production / commerce; commerce order gold / research /
culture / espionage. Give every civic at least one AI-visible line worth more than its upkeep, or `iAIWeight`.

### (c) A new civic CATEGORY - verdict

**Feasible with XML only; one small Python patch recommended (4), one optional (5); no DLL change needed to add
it.** The DLL names no civic option and no civic in code, sizes every array from the XML count, gives every
civilization a default civic in every category by itself, and repairs old saves on load (section 6). One or two
categories behave the same. The draft plan's JUSTICE and FOREIGN (defaults Blood Feud and Isolation, tech NONE,
listed first) fit.

Work list:
1. `Horizons_<B>_CIV4CivicOptionInfos.xml`, root `Civ4CivicOptionInfos/CivicOptionInfos/CivicOptionInfo`:
   `<Type>CIVICOPTION_HZ_X</Type>`, `<Description>TXT_KEY_CIVICOPTION_HZ_X</Description>`. Nothing else.
2. `Horizons_<B>_CIV4CivicInfos.xml`: the FIRST entry of the category is its default: `TechPrereq` NONE (or
   omitted), no `Upkeep`, `iAnarchyLength` 0 and **no effect tag at all** (reason: on an old save it is set without
   its effects being applied, section 6c). Exactly one tech-less civic per category. Then 7-9 civics with a tech.
3. Texts: option name, civic texts, and `TXT_KEY_CIVICOPTION_ABBR_HZ_X` (short column title) for patch 4.
4. Python patch `Screens\Advisors\CvForeignAdvisor.py:926-946`: add one header entry per new option after the
   GARBAGE line and raise `w = 20*dx + 32` by one `dx` per new option. Without it the page still works, but the
   new column has no title and the favourite-civic icon sits one column right of its title, outside the row panel.
5. Python patch `Contrib\DynamicCivNames.py:117`: loop over `min(len(prevCivics), GC.getNumCivicOptionInfos())`
   (the pack already patches this file). Optional: it only matters in a game with the Revolution option, which
   the user's save does not have (trap 9).
6. No civilization entry is edited (`checkInitialCivics`), no leader entry, no trait entry.
7. `tools\integrate.py` and `tools\hz_validate.py` must learn the two file roots (`build_refs.py:50` knows civics
   only as a reference kind). Validator checks to add: `CivicOptionType` present and known; exactly one tech-less
   civic in a new option and it is first; no tech-less civic added to an old option; every type name in every list
   resolves (above all `BuildingProductionModifiers`); `TechPrereq` exists and is not a disabled tech.
8. Run the removal test G7 BEFORE the user's save meets the new civics (trap 1): it decides whether "can be
   removed again" is true after an AI or the player has adopted one.

### (d) What must be tested in the running game

- G0 start to the main menu: no "XML Error" box; `Logs\Xml_MissingTypes.log` names no `CIVIC_HZ_`, `CIVICOPTION_HZ_`
  or civic tech; console: `GC.getNumCivicOptionInfos()`, `GC.getNumCivicInfos()` = 183 + N, every new civic has
  index >= 183, the right `getCivicOptionType()`, `getTechPrereq() != -1` (except the default).
- G1 new game: `getCivics(i) != -1` for every option and every player including NPCs, and it is the default in
  the new option - with at least one Horizons civilization among the players (the civilization's own slot is
  not exposed to Python; the repair loop is the same for every civilization, `CvGlobals.cpp:3137-3166`).
- G2 the 2024 save: loads without "Unreadable Save Game"; every living player has the default in the new option;
  answer the recalculation popup once with yes and once with no and compare yield / commerce modifiers and upkeep
  (must be equal when the default is effect-free); 3 turns without a line in `PythonErr.log`.
- G3 round trip: adopt a new civic in each touched category, read the player totals (yield / commerce modifiers,
  maintenance modifiers, building happiness, a property), switch back: totals equal the start (no drift).
- G4 screens: civics screen in BOTH display types (button top left), scrolled to the last category and to the
  right end of the longest row; Foreign Advisor "Info" tab; pedia page of a new civic and of a building it gates;
  WorldBuilder player page; treasury hover; tech tree icon and "new civic" popup when the tech arrives.
- G5 AI: autoplay 100 turns on the save and on a fresh game: count `civicChanged` events per AI (flag more than 2
  per 25 turns, and any chain during a golden age); confirm that some AI adopts each kind of new civic.
- G6 save after an AI adopted a new civic, reload: loads. G7 removal: that save with the civic files (and, in a
  second pass, the category file) taken out. Expected by the source: it loads, every player who ran a removed
  civic holds the category's initial civic, and after accepting the recalculation the totals match a player who
  never had it. If instead "Unreadable Save Game ... missing class CIVIC_HZ_..." appears, the two-line DLL change
  of trap 1 is required for any uninstall.
- G8 a building with `PrereqOrCivics` + `bRequiresActiveCivics` 1: disabled when the civic is dropped, restored
  when it returns; without the flag it keeps working.
- G9 game options: already known for the user's save from an earlier run (`bench\out\r6d2b\bench.log:57`, the
  hook prints every option that is on): Revolution, Overexpansion Penalties (city limits), Personalized Map,
  Fixed Borders, Inquisitions and Religion Disabling are all OFF; United Nations and Advanced Diplomacy are on.
  So in that game the Rev tags, `iCityLimit`, the landmark tags, `bFixedBorders` and the inquisition pair do
  nothing. Re-read only for a new game.
- G10 timing of the AI turns on the 161-city save before / after (+40 civics = +22 % work in `AI_civicValue`,
  which walks every building for every civic it rates).
- G11 (cheap proof of trap 6) pedia page of the live civic Tribal (`CIVIC_TRIBAL`, merged by the Cultures
  module): the core XML gives +20 % production for Tribe / Settler / Colonist / Pioneer; I expect those lines to
  be missing from the effects text.
- Note for the tester: Python sees only about 45 getters of a civic (`CyInfoInterface1.cpp:292-350`: option,
  upkeep, tech, yield / commerce modifiers, building happiness / health / production, flavours, the Rev tags ...).
  Anarchy length, unit production lists and properties are not exposed - check them through player / city
  getters or the pedia text (`CyGameTextMgr().parseCivicInfo`). `CyPlayer.AI_civicValue(iCivic)` returns the
  AI's rating of any civic for any player (`CyPlayer.cpp:1569-1572`) - the quick way to calibrate new civics
  (compare each new civic with its category's live ones, for a small AI and for the 161-city empire).

### (e) Traps

1. **Removal after use hangs on one accident of ordering - test before promising an uninstall.** Every civic
   switch of every player is stored in a history that is read back WITHOUT "allow missing"
   (`CvPlayer.cpp:18705-18706`); a missing civic there means a message box "Unreadable Save Game" and an exception
   (`CvTaggedSaveFormatWrapper.cpp:1382-1391, 4306-4311`). By the source this does not fire: the check runs only
   on the FIRST lookup of a name, and `CvGame::read` looks every civic name up first, through the tolerant array
   reader (`CvGame.cpp:8312`, `CvTaggedSaveFormatWrapper.cpp:3440-3462`). That the game object is read before
   the players is the standard order and the DLL relies on it (`CvPlayer.cpp:18919-18922` sets a game flag that
   the reset in `CvGame::read`, `CvGame.cpp:8220, 892`, would otherwise wipe). Then a removed civic becomes -1 in
   the history (printed as "Unknown", `CvPlayer.cpp:4023-4024`) and the current slot falls back to the
   category's initial civic - WITHOUT undoing the removed civic's effects, so the recalculation popup must be
   accepted. Belt and braces, if the DLL is rebuilt anyway: `WRAPPER_READ_CLASS_ENUM_ALLOW_MISSING` on those two
   lines.
2. **A category without a tech-less civic crashes.** `checkInitialCivics` then leaves -1, every player gets
   `NO_CIVIC`, and the engine dereferences it without a guard (list in section 6b; on load `CvPlayer.cpp:18827`).
3. **A `TechPrereq` that does not resolve makes the civic free from turn 0** (only a line in
   `Xml_MissingTypes.log`; `CvXMLLoadUtility.h:153-158`, `CvTeam.cpp:5064-5067`). Same if a tech is later removed.
4. **A missing `CivicOptionType` in a NEW entry** gives option -1: Python files it under the LAST category
   (`CivicData.py:15`, negative index), the DLL indexes option -1.
5. **`BuildingProductionModifiers` with an unknown building name: no error, wrong target.** The reader invents an
   id (`IDValueMap.h:92` -> `CvGlobals.cpp:2686-2695`, a running counter from 0, `:149`), so the bonus lands on
   whatever building has that number.
   All other lists show an "XML Error" box (`CvXMLLoadUtility.cpp:229-246`) or drop the line silently (pass 3).
6. **Never write a module entry for a LIVE civic** (the Cultures `zDepend` pattern). The merge loses the civic's
   `UnitProductionModifiers` and the reason texts of its `CivicAttitudeChanges` (`CvInfos.cpp:9831-10273` copies
   neither), and changed values make the next switch subtract what was never added, until a recalculation.
7. **Never move a live civic to another tech.** `verifyCivics` (every turn, every player, `CvPlayer.cpp:3838,
   4207-4231`) silently replaces a civic its owner may no longer run with the first allowed civic of the category.
8. **The default of a new category must have no effects** (section 6c), and the recalculation popup appears on
   every load after an asset change (`CvInitCore.cpp:2203-2227`).
9. `DynamicCivNames` is ON in the user's settings (`UserSettings\RevDCM.ini:21`) and indexes a stored 15-entry
   list with the new option count (`DynamicCivNames.py:115-118`): IndexError for one round, but only in a game
   with the Revolution option (the list is recorded by `RevEvents.py:144-159, 746-751`). The user's save has it
   off, so this cannot fire there; a new game with Revolution and a category added mid-game would hit it.
10. AI: properties are invisible, percent happiness / health count only where cities lack them, and with no
    anarchy (golden age, no-anarchy traits) the AI switches for any gain every `MIN_REVOLUTION_TURNS` = 1 turn
    (section 4) - each switch is a "has adopted" message to the player. Avoid sets of near-equal civics. For a
    large empire a few terms swamp every other line (run `r6d2b`: about +-7.5 million between `iInflation` +10
    and -10; my reading, section 4): keep `iInflation` at 0 unless inflation is the point, and do not use
    `bMilitaryFoodProduction`.
11. Module civics are listed LAST in their category on the civics screen (index order, `CivicData.py:13-15`),
    whatever their era. An optional sort by tech column in `CivicData.py` is a Python-only change.
12. `iPopulationgrowthratepercentage` <= -100 breaks growth (`log` of zero or less, `CvPlayer.cpp:26753-26756`).
13. `iCorporationSpreadRate` is read into the landmark-happiness field and wipes `iLandmarkHappiness`
    (`CvInfos.cpp:9289-9290`).
14. Bench autoplay of the user's save lets the AI change player 0's civics on the first turn (run `r6d2b`: 12 of
    15 categories proposed, at least part of the set adopted). Civic tests on the save must set civics by script,
    or keep player 0 human.
15. A "foreign policy" civic cannot make the AIs like its owner by itself: attitude lines act on the AI that
    RUNS the civic carrying the line (section 2, Diplomacy). Use lines between the new civics of that category
    and `iAttitudeShareMod`; trade and war-weariness tags for the rest.

---------------------------------------------------------------------------------------------------------------

## 1. Loading

Module civic files load and their new civics are appended after the core ones. `LoadGlobalClassInfo` reads the core
file, then every module file whose name ends in `_CIV4CivicInfos.xml` (compare is lower-case, text after the last
`_civ4`), in the order of `MLF_CIV4ModularLoadingControls.xml` and alphabetically inside a folder; a new `Type` is
pushed to the end of the array, a known `Type` is merged. `.bak` copies in the core folder are not matched.

- `Sources\CvXMLLoadUtilitySet.cpp:1793-1904` (core, then - because `Caveman2Cosmos.ini` has `ModularLoading =
  0` - the branch `1858-1869` with `loadModControlArray`); `CvXMLLoadUtilitySetMod.cpp:243-324` (name match),
  `438-447`; append `CvXMLLoadUtilitySet.cpp:1610-1617, 1629`; merge `1631-1643`
  (`pClassInfo->copyNonDefaults(aInfos[uiExistPosition])`).
- Seen in a real game log: `bench\out\r6pic_fix7\logs\xml.log:1258-1263` reads the core civic file and then
  `modules\Cultures\zDepend_CIV4CivicInfos.xml`; `:970-972` reads the civic options from the core file only.
- Precedent `Assets\Modules\Cultures\zDepend_CIV4CivicInfos.xml`: three MERGE entries (`CIVIC_FOLKLORE`,
  `CIVIC_DIVINE_CULT`, `CIVIC_TRIBAL`, no `CivicOptionType`, one `ImprovementYieldChange` for
  `IMPROVEMENT_MOAI` each). It proves that module civic files are read; it does not add a civic. No live module
  has a `CIV4CivicOptionInfos` file.
- Order (`CvXMLLoadUtilitySet.cpp`): civic options 789, upkeep 790, properties 796, specialists 797, **techs 799**,
  features 800, bonuses 811, improvements 816, unit combats 817, hurries 822, special buildings 832,
  **buildings 833, civics 834**, units 842, traits 843, leaders 844, civilizations 855, events 882-883; delayed
  resolution 887; pass 3 for buildings 890-894 and civics 896-900. Each call loads core AND modules before the
  next class starts, so a civic may name a module tech, building, improvement, specialist ... directly.
- Second pass inside a civic: only `UnitProductionModifiers` (units load later) and `CivicAttitudeChanges`
  (civic to civic) - both stored as text and resolved in `readPass3` (`CvInfos.cpp:9452-9478, 9732-9767,
  9773-9829`); an unknown name there is dropped without a message.
- References TO civics: building `PrereqOrCivics` / `PrereqAndCivics` by pass 3 (`CvBuildingInfo.cpp:2828-2873,
  3228-3264`); unit `PrereqOrCivics` direct (`CvUnitInfo.cpp:4187`); leader `FavoriteCivic` (`CvInfos.cpp:15578`);
  civilization `InitialCivics` (`10857-10897`); vote `ForceCivics` (`16676`); outcome `PrereqCivic` (`26008`);
  trait `CivicOptionNoUpkeepTypes` (delayed, `CvTraitInfo.cpp:3407`). All by name.
- `TechPrereq`: `GetOptionalTypeEnum` -> `getInfoTypeForString`; unknown name = -1 with a log line only
  (`CvXMLLoadUtility.h:136-160`, `CvGlobals.cpp:2648-2667`). `CivicOptionType` and `Upkeep` go through
  `GetInfoClass`, which shows an "XML Error" box for an unknown name (`CvXMLLoadUtility.cpp:229-246`).
- Not validated: the live core file has `iCityLimit` right after `Upkeep` (`CIV4CivicInfos.xml:411-413`) and uses
  `BuildingProductionModifiers`, `UnitProductionModifiers`, `CivicAttitudeChanges` (`:526, 656, 666`), none of
  which the XDR lists for `CivicInfo` or in that order (`Schema\C2C_CIV4GameInfoSchema.xml:1168-1300`); see also
  `content\r6\ENGINE_FACTS_R6.md:47, 120-121`.

SAFE: new civics from `Horizons_<BATCH>_CIV4CivicInfos.xml`, with module techs as `TechPrereq`.
UNVERIFIED: a module `*_CIV4CivicOptionInfos.xml` (same template function as every other class; no live precedent).

## 2. Tags

`CvCivicInfo::read` = `CvInfos.cpp:9201-9771`; defaults in the constructor `8069-8202` (all numbers 0, flags
false, `TechPrereq` / `Upkeep` / `CivicOptionType` none). A missing tag is written as its default
(`CvXMLLoadUtility.h:269-283`). Effects are applied in `CvPlayer::processCivics` (`CvPlayer.cpp:18145-18393`),
which does NOTHING for NPC players (`18150`). Unless noted the tag changes a player-wide counter that every city
reads. Numbers in brackets = line in `CvPlayer.cpp` where the tag is applied.

**Identity and cost.** `CivicOptionType`, `Type`, `Description`, `Civilopedia`, `Strategy`, `Help`, `Button`
(`CvInfos.cpp:172-183`), `TechPrereq`, `iAnarchyLength` (`CvPlayer.cpp:9058`), `Upkeep` (`14375-14414`),
`bPolicy` (switching TO such a civic adds no anarchy, `9056`; 0 live uses), `iAIWeight`, `Flavors`,
`WeLoveTheKing` (`CvCity.cpp:10398-10412`), `Categories` (read `9385`, used nowhere).

**Economy.** `YieldModifiers` [18218] -> `CvCity.cpp:11103`; `CapitalYieldModifiers` [18219] -> `11113-11116`;
`TradeYieldModifiers` [18220]; `CommerceModifiers` [18226] -> `CvCity.cpp:11866-11870`;
`CapitalCommerceModifiers` [18227]; `SpecialistExtraCommerces` [18228]; `SpecialistYieldPercentChanges` [18286],
`SpecialistCommercePercentChanges` [18290]; `ImprovementYieldChanges` [18262] -> `CvPlot.cpp:8124`;
`TerrainYieldChanges` [18341]; `iTradeRoutes` [18201]; `iForeignTradeRouteModifier` [18266] -> `CvCity.cpp:11408`;
`iSharedCivicTradeRouteModifier` (not accumulated: read per route when BOTH owners run this same civic,
`CvCity.cpp:11413-11419`); `bNoForeignTrade` [18362]; `iInflation` [18273] -> `CvPlayer.cpp:8082`;
`iHurryCostModifier` [18274], `iHurryInflationModifier` [18275], `Hurrys` [18387]; `BonusMintedPercents` [18312],
`BonusCommerceModifiers` [18315]; `iTaxRateUnhappiness` [18351] (unhappy = gold slider % x value / 100,
`26650`).

**Maintenance and unit upkeep.** `iDistanceMaintenanceModifier` [18184] -> `CvCity.cpp:7678-7685`;
`iNumCitiesMaintenanceModifier` [18185] -> `7755`; `iHomeAreaMaintenanceModifier`, `iOtherAreaMaintenanceModifier`
[18186-18187] -> `CvArea.cpp:825-827`; `iCorporationMaintenanceModifier` [18359] -> `CvCity.cpp:7882, 21572`;
`iFreeUnitUpkeepCivilian` / `Military` [18193-18194], `...PopPercent` [18195-18196], `iCivilianUnitUpkeepMod`,
`iMilitaryUnitUpkeepMod` [18197-18198], `iDistantUnitSupportCostModifier` [18269].

**Growth and people.** `iPopulationgrowthratepercentage` [18358] (log-multiplicative, `26753-26756`; city use
`CvCity.cpp:6107`); `iExtraHealth` [18354]; `bNoUnhealthyPopulation`, `bBuildingOnlyHealthy` [18355-18356];
`iFreeSpecialist` [18200] -> `CvCity.cpp:5850`; `FreeSpecialistCounts` [18255]; `SpecialistValids` [18254];
`iGreatPeopleRateModifier`, `iGreatGeneralRateModifier`, `iDomesticGreatGeneralRateModifier`,
`iStateReligionGreatPeopleRateModifier` [18179-18182]; `iWorkerSpeedModifier`, `iImprovementUpgradeRateModifier`
[18190-18191].

**Happiness and health.** `iCivicHappiness` [18348] -> `CvCity.cpp:19796-19799`; `iCivicPercentAnger` (read from
the civic while its owner runs it: value x 10 over a divisor of 1000, times population, `CvPlayer.cpp:8677-8685`,
`CvCity.cpp:5722-5732`); `iLargestCityHappiness` [18349] (cities ranked up to the world size's target number,
`CvCity.cpp:5643-5650`); `iHappyPerMilitaryUnit` [18352] -> `CvCity.cpp:8439-8442`; `iWarWearinessModifier`
[18379]; `bNoCapitalUnhappiness` [18350]; `iForeignerUnhappyPercent` [18377] -> `CvCity.cpp:5758`;
`BuildingHappinessChanges`, `BuildingHealthChanges` [18238-18239] (per building type, `13653-13675`);
`FeatureHappinessChanges` [18249]; `ImprovementHappinessChanges`, `ImprovementHealthPercentChanges` (read from the
civic per plot, `CvCity.cpp:9349-9362, 19724-19728`).

**Military.** `iFreeExperience` [18189], `iExpInBorderModifier` [18205], `iMilitaryProductionModifier` [18192],
`UnitCombatProductionModifiers` [18334], `UnitProductionModifiers` [18244], `iMaxConscript` [18199] (scaled by
world size, `CvGameCoreUtils.cpp:250-258`), `bMilitaryFoodProduction` [18360], `bUpgradeAnywhere` [18207],
`iExtraCityDefense` [18270], `iNationalCaptureProbabilityModifier`, `iNationalCaptureResistanceModifier`
[18344-18345].

**Religion.** `bStateReligion` [18366], `bNoNonStateReligionSpread` [18367], `iStateReligionHappiness`,
`iNonStateReligionHappiness` [18368-18369], `iStateReligionUnitProductionModifier`,
`iStateReligionBuildingProductionModifier`, `iStateReligionFreeExperience` [18202-18204], `iReligionSpreadRate`
[18267] -> `CvCity.cpp:16622`; `bAllowInquisitions`, `bDisallowInquisitions` [18213-18214];
`bAllReligionsActive`, `bBansNonStateReligions` [18382-18383] (one counter: +1 / -1).

**Buildings, corporations, properties.** `BuildingProductionModifiers` [18231-18234]; `BuildingCommerceModifiers`
[18298] (percent commerce in each city that has the building, `27363-27382`); `BuildingCommerceChanges` [18306];
`SpecialBuildingNotRequireds` [18391]; `bNoCorporations`, `bNoForeignCorporations` [18363-18364];
`PropertyManipulators` (`CvInfos.cpp:9769`; handed to the property solver for the player,
`CvGameObject.cpp:626-633`).

**Diplomacy.** `CivicAttitudeChanges` (`CvPlayerAI.cpp:26923-26947`): the line sits on the civic of the AI that
FEELS and names the civic of the player who is JUDGED - for each civic I run, its value toward each civic the
other runs. So AIs change their mind about a player who adopts a new civic only if a civic the AI itself runs
lists it: new civics can list each other and live civics (pass 3), live civics cannot list new ones (trap 6).
`iAttitudeShareMod` (`26949-26961`) works both ways when both run the same civic.

**Revolution index.** Accumulated always: `iRevIdxLocal`, `iRevIdxNational`, `iRevIdxDistanceModifier`
[18371-18373], `iRevIdxHolyCityGood` / `Bad` [18208-18209], `fRevIdxNationalityMod`, `fRevIdxBadReligionMod`,
`fRevIdxGoodReligionMod` [18210-18212]. Read by Python only: `iRevIdxSwitchTo`, `iRevReligiousFreedom`,
`iRevLaborFreedom`, `iRevEnvironmentalProtection`, `iRevDemocracyLevel`, `fRevViolentMod`, `bCommunism`,
`bFreeSpeech`, `bCanDoElection` (`Python\Revolution\RevUtils.py:744-1029`, `Gameready\Revolution.py:888-900`;
naming in `Contrib\DynamicCivNames.py:406-467, 595-602`).

**Read but dead.**
- `iLandmarkHappiness`: overwritten by the next line, which reads `iCorporationSpreadRate` into the same field
  (`CvInfos.cpp:9289-9290`). Three live civics set it to no effect.
- `iCorporationSpreadRate`: lands in the landmark field; `getCorporationSpreadRate()` is always 0 [18268].
- `iEnslavementChance` [18272], `iFreedomFighterChange` [18271], `bFreedomFighter` [18280]: summed on the player,
  no reader anywhere in the DLL or Python (the AI still adds value for the last two, `CvPlayerAI.cpp:13657-13703`).
- `Categories`; `fRevIdxDistanceMod` (in two live civics and the XDR, not read); XDR-only names never read:
  `iHappyPerMilitaryUnitPercent`, `bAllowSlaves`, `bChooseCurrency`, `iContemporaryFactor`,
  `iFoodConsumptionPerPopulation`.

**Only with a game option** (every option named here is OFF in the user's save, `bench\out\r6d2b\bench.log:57`).
Revolution (`GAMEOPTION_UNSUPPORTED_REVOLUTION`): the whole Rev group
(`RevolutionInit.py:94`; AI part `CvPlayerAI.cpp:13319`). `GAMEOPTION_EXP_OVEREXPANSION_PENALTIES`: `iCityLimit`
(`CvInfos.cpp:8950-8958`), with it `iCityOverLimitUnhappy` (`CvCity.cpp:5773-5782`) and the adoption block
(`CvPlayer.cpp:8558-8561`). `GAMEOPTION_MAP_PERSONALIZED`: `bNoLandmarkAnger`, `LandmarkYieldChanges`
(`CvCity.cpp:5764-5771`, `CvPlot.cpp:8213-8216`). `GAMEOPTION_CULTURE_FIXED_BORDERS`: `bFixedBorders`
(`CvPlayer.cpp:30251-30259`). `GAMEOPTION_RELIGION_INQUISITIONS`: the inquisition pair (`10164-10167`).

SAFE: the whitelist in (a). RISK: the dead tags look alive in the pedia text. UNVERIFIED: the standard BtS meaning
of tags whose city-side reader I did not open (`TradeYieldModifiers`, `FreeSpecialistCounts`, `SpecialistValids`,
`TerrainYieldChanges`, `BonusMintedPercents`, the unit-upkeep group).

## 3. Balance reference

Live values (core XML, `civic_census.py`). Y = `YieldModifiers` food / production / commerce; C =
`CommerceModifiers` gold / research / culture / espionage; M = maintenance distance / cities / home / other /
corporation. Rev values and flavours omitted.

| Civic (category, tech, era) | Upkeep, anarchy | Y | C | M | Other lines |
|---|---|---|---|---|---|
| Monarchy (Government, Monarchy, Ancient) | MEDIUM, 1 | 2/3/2 | 3/2/2/5; capital 2/0/3/3 | +20/+20/+5/+4/+5 | great general +10; XP +1; military production +10; free military upkeep 15 per 100 pop; conscript 3; state religion happy +1, units +5; Noble unlimited; +1 happy on 3 buildings; 31 building production lines 5-20; Noble / Lord units +20; attitude +1 toward Monarchy |
| Republic (Government, Democracy, Classical) | MEDIUM, 1 | 5/4/3; capital 0/0/3 | 4/3/3/2; capital 3/2/3/3 | +15/+20/+5/+5/+5 | happy +3; +1 trade route; workers +10; military production +10; great general +20; war weariness +5; +3 happy Independence Hall |
| Bureaucracy (Rule, Civil Service, Medieval) | HIGH, 1 | 1/1/1; capital 0/0/3; trade 3/3/2 | 3/2/1/1; capital 4/1/0/2 | +15/+10/+5/+3/+3 | war weariness +5; 6 administration buildings +20 production |
| Guilds (Economy, Guilds, Medieval) | MEDIUM, 1 | 3/3/3; trade 5/5/5 | 3/3/2/2; capital 2/2/2/1 | +10/+10/+2/+3/-50 | inflation +10; hurry cost +10; gold hurry; specialist research +50 % (scientist +100 %) |
| Serfdom (Workforce, Feudalism, Medieval) | MEDIUM, 1 | 3/3/2; trade 2/1/2 | 0/1/0; capital 2/2/0 | - | health -1; workers +5; upgrades +5; +1 gold per specialist; farms +1 food |
| Mercantilism (Economy, Mercantilism, Renaissance) | HIGH, 1 | trade 3/4/5 | 5/1/1/1; capital 5/1/2/1 | +5/+7/+3/+5/-50 | no foreign trade; no foreign corporations; inflation +20; hurry cost -50; gold hurry |
| Free Market (Economy, Economics, Renaissance) | MEDIUM, 1 | 3/3/4; trade 3/3/3 | 3/2/1/1 | +5/+5/+4/+6/0 | health +1; +1 trade route; inflation +10; gold hurry; +1 happy on 2 buildings |
| Gold Standard (Currency, Nationalism, Renaissance) | HIGH, 1 | 0/0/3; trade 0/0/3 | 5/0/0/0 | - | happy +1; +1 trade route; inflation -5; foreign routes +10 %; gold hurry |
| Socialized (Welfare, Labor Unions, Industrial) | HIGH, 2 | - | -4/2/-1/0 | +10/+10/+5/+3/+30 | happy +1; war weariness +10; health +1..+3 on 7 or more medical / housing buildings; happy +1 / -1 on 3 buildings |
| Compulsory (Education, Compulsory Education, Industrial) | HIGH, 0 | 5/4/2 | 5/4/3/3 | - | great people +5; workers +10; upgrades +10; education +7 per turn per city; 3 schools +20 production |
| Technocracy (Government, Virtual Society, Information) | HIGH, 1 | 5/6/2 | 5/5/-3/5 | +15/+10/+15/+10/+10 | great people -10; 2 free scientists + 2 free engineers per city; scientist research +150 %, engineer +200 %; +1 research per specialist; +5 happy Telescreen |
| Post-Scarcity (Economy, Utopia Destiny, Transhuman) | HIGH, 2 | 5/5/5 | 0/0/0/-5 | 0/+10/0/0/-10 | no corporations; hurry cost +33; gold hurry; air and water pollution -25 per turn per city |
| Ascendancy (Power, Kardashev Ascension, Stellar) - the top | EXTREME, 3 | 5/15/5 | 5/7/5/-10 | -10/-10/0/0/0 | great people +20; happy +2; +2 trade routes; crime -25; free military upkeep 45 per 100 pop |

The 15 defaults (tech-less, first in each category) are penalties: no upkeep, yields and commerce -1..-5,
maintenance +2..+35, growth +10..+50 (e.g. Anarchism: commerce -2/-2/-3/-3, maintenance +35/+35).

Typical magnitude per era (non-zero live values of civics on live techs, median in brackets; era of the civic's
tech; "Stellar" = `C2C_ERA_GALACTIC`; civics per era: Prehistoric 12, Ancient 19, Classical 16, Medieval 14,
Renaissance 21, Industrial 10, Atomic 15, Information 4, Nanotech 12, Transhuman 11, Stellar 31). Yield and
commerce columns show the POSITIVE lines; trade-off lines run -1..-5 up to the Atomic era and -5..-20 (culture
once -50) after it.

| Era | Upkeep (most common) | Anarchy | Each yield line | Each commerce line | Distance / cities maintenance |
|---|---|---|---|---|---|
| Prehistoric | LOW | 1 | 1-3 (2) | 1-2 | +5..+25 (10) |
| Ancient | LOW, some MEDIUM | 1 | 1-4 (2) | 1-5 (2) | +5..+25 (12) |
| Classical | MEDIUM, some LOW | 1 | 1-6 (3) | 1-5 (2) | +2..+20 (10) |
| Medieval | MEDIUM, some LOW | 1 | 1-5 (3) | 1-5 (2-3) | -5..+20 (10) |
| Renaissance | MEDIUM / HIGH | 1 | 1-6 (3-4) | 1-7 (3-5) | -10..+20 (10) |
| Industrial | HIGH | 1-2 | 2-5 (2-3) | 1-6 (2-3) | +10..+20 (10) |
| Atomic | HIGH / MEDIUM | 1-2 | 1-7 (2-3) | 1-7 (3-5) | +5..+20 (15) |
| Information | HIGH | 1-2 | 2-6 | 1-7 (5) | +10..+15 |
| Nanotech | HIGH / EXTREME | 1-3 (2) | 1-5 (3-5) | 1-20 (3) | -50..+10 (10) |
| Transhuman | HIGH | 1-3 | 1-10 (4-5) | 2-15 (3-10) | -15..+15 (10) |
| Stellar | EXTREME / HIGH | 1-4 (1) | 3-10, production to 20 (5-6) | 1-25 (5) | -10..+60 (5) |

Upkeep (`CvPlayer.cpp:14375-14414`): `max(0, (population - 8) x P / 100) + max(0, (cities - 1) x C / 100)`, then
the player's upkeep modifier, then the handicap's `iCivicUpkeepPercent` (Settler 40, Noble 100, Emperor 160,
Deity 200, Nightmare 240; `CIV4HandicapInfo.xml`), for the AI also `iAICivicUpkeepPercent` and a per-era term;
minimum 1 gold; nothing if
the tag is missing, during anarchy, or with a trait that frees the category. `CIV4UpkeepInfo.xml`: LOW P 6 / C 20,
MEDIUM 12 / 40, HIGH 24 / 60, EXTREME 48 / 80; offsets -8 and -1 (`GlobalDefines.xml:983-988`). At the user's
scale (161 cities, 11,000 population, handicap factor 100 %): **LOW 691, MEDIUM 1,383, HIGH 2,734, EXTREME 5,404
gold per turn per civic** (x 2.4 at most) - nothing against a 1.3-billion treasury. Upkeep is a balance lever
for the AI only.

SAFE: numbers above are computed from the live XML. UNVERIFIED: the user's actual handicap factor and upkeep modifier.

## 4. AI

- When: every AI turn `AI_doCivics` (`CvPlayerAI.cpp:486, 17220-17766`), behind a timer: 25 turns
  (`CIVIC_CHANGE_DELAY`, `:39`) after each look, reset to 0 by every new tech (`CvTeam.cpp:5288`). Never for a
  human (`:465-468`) - but the bench's autoplay makes player 0 an AI. Only categories with more than one allowed
  civic are examined (`17387-17389`).
- How: per category the best of all allowed civics by `AI_civicValue` with the current one taken out
  (`13028-13051`, `17392-17423`), up to as many passes as there are categories (`17433`). A new civic must be
  strictly better (`17398`).
- Value (`13084-15248`), in rough gold-per-turn units, C = cities, P = population: start `6 x C + iAIWeight x C`
  (`13150`); `- 0.8 x upkeep` (`13159`); yields `Y x C / 2` times 3 (food), 2 (production) or 4/3 (commerce)
  (`14247-14280`); commerce `c x C / 3` times the AI's commerce weight / 100 (`14301-14322`); great people
  `x C / 10` (`13167`); distance and city maintenance `- x (C - 3) / 8` each (`13179-13186`); free specialists
  `12 x C` each (`13733`, `14233`); trade routes about `2 x C` each (`14815-14831`); war weariness `- x C / 50`
  (10 at war, `14225`); building / unit production lists a flat 0.4 per point, NOT scaled by cities
  (`13546-13548`, `13572`); buildings the civic enables or disables: capital's building value x instances / 6
  (`13749-13906`); flavours leader x civic (`14104`); attitude changes toward AIs (`14118-14169`); happiness and
  health through a per-city model that is worth nothing where cities already have a surplus (`14340-14436`,
  `14502-14796`, cap `13069-13081`); favourite civic x 1.25 + 6 C + 20 (`15218-15227`).
- Ignored (no line in the function): `PropertyManipulators`, `iHomeAreaMaintenanceModifier`,
  `iOtherAreaMaintenanceModifier`, `iForeignTradeRouteModifier`, `iNationalCapture...`, `iHurryCostModifier`,
  `iHurryInflationModifier`, `iSharedCivicTradeRouteModifier`, `iForeignerUnhappyPercent`, `bFixedBorders`,
  `bNoCapitalUnhappiness` (alone), `LandmarkYieldChanges`, `BonusCommerceModifiers`, `iReligionSpreadRate`, all
  Python-only Rev tags. A civic made only of these is rated like an empty civic: 6 per city minus 80 % of its
  upkeep - it loses to any free default the AI does not rate negative.
- Seen in a real run (`bench\out\r6d2b\logs\BBAI.log:113-132, 323`; the copy of the user's save, player 0 = the
  161-city empire under bench autoplay): on its first turn the AI wanted to change 12 of the 15 categories, e.g.
  Guilds -> Planned (-7,482,996 against +7,555,718), Technocracy -> Chiefdom (44,805 against 731,922), Vassal
  Levies -> Conscription (46,382 against 731,763), Egalitarian -> Feudal (10,673 against 214,660), Subsidized ->
  the tech-less default Survival (804 against 19,363). The first set was adopted (the next entry starts from the
  new civic); one or two turns later it was rating again and proposing the next change (3,360 against 4,017) -
  an empire that gains a tech almost every turn is re-rated almost every turn. The rating took about 3 seconds.
  A 6-city AI in the same game rated its civics 163 to 217 and proposed a change for +3.
  Which term made the big numbers is my reading of the civics' tags, not logged (the per-term log needs log level
  3): Guilds / Planned differ by `iInflation` +10 / -10 (`13280-13291`); Chiefdom and Conscription share only
  `bMilitaryFoodProduction` (`13294-13316`: minus a quarter of the summed city food difference in peace); Feudal
  has `CapitalYieldModifiers` 4/3/5 (`14258`: times the capital's own yield / 80). So at the user's scale a few
  terms outweigh everything else by factors of 10 to 1,000, ordinary lines are worth thousands, and small AIs
  decide on a few points.
- Brakes: after a switch the next one must gain twice as much, decaying 5 % a turn (`17227`, `17547`, `17748`);
  it may wait for a better civic one era ahead (`17557-17664`); anarchy must pay back within min(50, turns since
  the last revolution) turns (`17669-17691`).
- Where the brakes are off: if the player has no anarchy at all or is in a golden age, every positive gain is
  taken and the timer is `MIN_REVOLUTION_TURNS` = 1 (`17544-17545`, `17740-17750`, `GlobalDefines.xml:814`). Civic
  values move with happiness, health and war plans, so near-equal civics can alternate turn after turn there. Each
  switch runs `checkBuildings` in every city and sends "X adopted Y" to everyone who knows the player
  (`CvPlayer.cpp:14498-14536`).
- Favourite civic: by name in the leader entry; raises the value, gives the attitude bonus while both run it
  (`CvPlayerAI.cpp:7157-7176`), makes the AI ask for it and refuse to leave it (`10061-10067`). No live leader can
  favour a new civic unless a leader entry names it.

SAFE: new civics with ordinary yield / commerce / maintenance lines are seen and compared.
RISK: property-only civics are never chosen; many near-equal civics raise switching in golden ages.

## 5. The civics screen and other screens

`Python\Screens\Advisors\CvCivicsScreen.py` (542 lines), fed by `Python\DataStorage\CivicData.py` (one list per
category, civics in index order, `:4-15`). Nothing counts categories or civics by hand. Two display types, toggled
by the scroll button top left, remembered in `UserSettings\CivicScreen.txt` (the user has `Type = 1`):

- Type 1, list (`drawCivics1`, `:253-317`): a 428-pixel scroll column on the left; per category one panel with the
  name and one text line per civic (32 to 40 pixels each); details on the right. Vertical scrolling only, so any
  number of civics and categories fits; two more categories simply lengthen the column.
- Type 0, icons (`drawCivics0`, `:184-251`): one row of buttons per category inside one scroll panel; a row is
  centred while `n x (size + 12) + 28` is narrower than the screen minus 14 (`:222-225`), with size 64 / 56 / 48
  above 1700 / above 1400 / other widths (`:83-91`). 18 civics need 1,396 / 1,252 / 1,108 pixels, which fits
  every screen from 1,123 pixels wide. Limits: 24 civics at 1,920 wide, 20 at 1,440, 20 at 1,280, 16 at 1,024.
  A wider row starts at the left edge and runs out to the right; the header is repeated further right for that
  case (`:230-233`).
- Other lists: pedia index alphabetical over all civics (`Pedia.py:1171-1174`, `1337-1350`); civic page generic
  (`PediaCivic.py`); building / unit / improvement / leader pages loop over all civics (`PediaBuilding.py:492-517`,
  `PediaUnit.py:275-289`, `PediaImprovement.py:200-263`, `PediaLeader.py:87-89`); tech tree and tech popup
  (`CvTechChooser.py:573, 884`, `Contrib\TechWindow.py:282`); treasury hover per category
  (`CvMainInterface.py:5254-5258`); WorldBuilder player page, as many 160-pixel columns as fit
  (`WBPlayerScreen.py:264-293`); debug screen (`CvDebugInfoScreen.py:220-225`); autolog (`autologEventManager.py:
  1491-1590`); WB save files by type name (`pyWB\CvWBDesc.py:565-566, 2036`). All generic.
- The one hard-coded place: Foreign Advisor, "Info" page - a tuple of the 15 category abbreviations plus
  "favourite civic" and a row width of `20*dx` (`CvForeignAdvisor.py:926-946`), while the icons are drawn for
  every category (`:1026-1032`).
- The revolution popup is DLL code and generic (`CvDLLButtonPopup.cpp:1514-1582`); one popup per new tech, for
  the last matching civic (`CvTeam.cpp:5566-5603`).
- Lookups by NAME (untouched by additions, listed as asked): `DynamicCivNames.py:331-338, 397-399`
  (CIVICOPTION_GOVERNMENT / POWER / MILITARY; MONARCHY, DESPOTISM, TOTALITARIANISM, FEDERALISM, LEGISLATURE,
  PACIFISM, REPUBLIC) plus the flags `bCommunism`, `bCanDoElection`, `bFreeSpeech`, `iRevLaborFreedom` - a new
  government civic gets a sensible state name only through those flags; `CvEventManager.py:306-307, 337, 1973`
  (CIVICOPTION_POWER, TECHNOCRACY, CONSCRIPTION); `DancingHoskuld\InitMilitaryPromos.py:32-33` (MARTIAL,
  VOLUNTARY); `EntryPoints\CvRandomEventInterface.py` (about 18 civics and CIVICOPTION_GOVERNMENT / ECONOMY,
  lines 1106-5603; its civic lists are built with `getNumCivicOptionInfos`, e.g. `:5430-5443`). The Revolution
  Python names no civic.

With the draft plan (`CIVICS_PLAN_R7_draft.tsv`: 50 civics in old categories, two new categories of 10, 253
civics in all) the largest category is Education with 18, five have 17; the two tech-less civics are exactly the
two new defaults; every existing tech it names is live and of the stated era. The Foreign Advisor row with two
more columns is `22*dx + 32` = 1,616 / 1,440 / 1,264 pixels wide for the three icon sizes (`CvForeignAdvisor.py:
95-102, 890-896, 919`): 14 pixels too wide on a 1,440 screen, fine at 1,280, 1,366, 1,600 and 1,920. The bench
runs at 1,024 x 768 unless told otherwise (`bench\SHOTS.md:193`): there the icon rows of 17-18 civics and the
Foreign Advisor run off to the right - use 1,600 x 900.

SAFE: 16-18 civics per category and 16-17 categories in the list display (the user's setting).
UNVERIFIED: the icon display with a row wider than the screen; the scroll column with about 250 civics.
RISK: Foreign Advisor header without patch (cosmetic).

## 6. A new civic category

**(a) Loading and the enum.** `CivicOptionTypes` and `CivicTypes` are open enums (`CvEnums.h:1929-1937`); the
option list is whatever the XML holds (`CvXMLLoadUtilitySet.cpp:789`; reader `CvInfos.cpp:8040-8052`: `Type`,
`Description`, `bPolicy`). A search of all `Sources` for `CIVICOPTION_` and `CIVIC_` type strings finds none.
Every per-option array is sized by `getNumCivicOptionInfos()` (`CvPlayer.cpp:1148-1159`, `CvPlayerAI.cpp:
17315-17319`, `CvMessageData.cpp:406-446`, `CvDeal.cpp:1020`, `CvDLLButtonPopup.cpp:361, 1517`). Python: only the
Foreign Advisor header.

**(b) Initial civics.** `InitialCivics` is a list of civic names; each goes into the slot of its own category;
slots not named hold 0, a civilization without the tag returns -1 (`CvInfos.cpp:10857-10897, 10722-10726`,
`CvXMLLoadUtility.h:556`). After all XML is loaded `checkInitialCivics` walks every civilization and every
category and, where the slot holds no civic or a civic of another category, puts in the FIRST civic (index order)
of that category that has no `TechPrereq` (`CvGlobals.cpp:3134-3167`, called at `:3064`, from
`CvXMLLoadUtilitySet.cpp:960`). That is the cheapest safe default: one tech-less civic placed first in the new
category - no civilization entry is touched, and the pack's civilization merge entries stay valid (their unnamed
16th slot is 0, which the check replaces). If none exists there is only an assert and the slot stays -1. New
players copy these slots (`CvPlayer.cpp:456-459, 1502-1510`).
`NO_CIVIC` can therefore only appear when a category has no tech-less civic. `verifyCivics` does not repair it
(`canDoCivics(NO_CIVIC)` is true, `CvPlayer.cpp:8548-8551`). Unguarded uses that would then fail:
`CvGameObject.cpp:632` (every property pass of every player), `CvCity.cpp:11415-11417` (trade routes, both sides
without civic), `CvPlayer.cpp:18827` (load), `9056-9058` (anarchy length), `CvPlayerAI.cpp:13497`, `17414, 17491,
17525` (log arguments), `CvCity.cpp:8604, 8637, 8642, 8664, 8785, 8789` (AI happiness / health), `CvGameTextMgr.
cpp:16600-16602, 35363-35366`; Python `CvForeignAdvisor.py:1029`, `CvWBDesc.py:566`, `CvDebugInfoScreen.py:225`,
`autologEventManager.py:1589-1590`, `RevUtils.py:848, 860, 907, 919, 950, 981, 1013`, `CvCivicsScreen.py:352`.

**(c) Old saves.** Saves are always in the tagged format (`ALWAYS_USE_MAX_COMPAT_SAVES` 1,
`A_New_Dawn_GlobalDefines.xml:226`, `CvInitCore.cpp:1946`). The save carries the type names of all civics and
all options (`CvTaggedSaveFormatWrapper.cpp:807-814, 895-902, 1179, 1187`). `CvPlayer::read` resets the player (all
slots `NO_CIVIC`, `CvPlayer.cpp:18440, 1153-1158`), reads one civic per option THAT THE SAVE KNOWS, mapping option
and civic by name (`18793-18806`), then: "If any new civics were added they need to be initialized sensibly" - a
slot without a civic, or with a civic of the wrong category, gets the civilization's initial civic
(`18808-18820`). The per-option counters are name-mapped arrays; a new option starts at 0 (`18620-18621`).
The repair writes the slot directly: `processCivics` is not called, so the default's effects are not applied,
while its upkeep (computed live, `14417-14430`) is charged at once. Effects arrive only through a modifier
recalculation, which re-applies every civic (`28681-28690`) and is offered by a popup on each load after an asset
change (`CvInitCore.cpp:2203-2227`, also Ctrl-Shift-R, `CvEventReporter.cpp:66-73`). Declined, the first switch
away would subtract effects never added. Hence the rule: default = no effects, no upkeep.

**(d) Rules with one more category.** Anarchy: sum of `iAnarchyLength` of the changed civics (x 100, discount
for several, game speed, cities, modifiers, era), 0 if none has a length (`CvPlayer.cpp:9039-9098`); revolution
timer 1 turn plus anarchy (`8668`). Upkeep: one more term in the sum. AI: one more loop pass; the default is never
demanded in diplomacy (`CvPlayerAI.cpp:10069-10072`). Vassals and votes: by civic, generic (`CvPlayer.cpp:24400`,
`CvGame.cpp:8312`). Traits that free a category's upkeep name old categories only. No adoption message for the
default (`14523`).

SAFE: feasible with XML only, by the source. UNVERIFIED: until G0-G2 have run.
UNVERIFIED: removal after use (trap 1, test G7) - the only possible reason to touch the DLL
(`CvPlayer.cpp:18705-18706`).

## 7. Buildings and units tied to civics

- Building `PrereqOrCivics` (one of) and `PrereqAndCivics` (all of): tested when the building is to be
  constructed (`CvPlayer.cpp:6787`, `26340-26367`). The requirement is continuous ONLY with
  `<bRequiresActiveCivics>1</bRequiresActiveCivics>` on the building (`CvBuildingInfo.cpp:2624`): then every civic
  change runs `checkBuildings` in every city, which disables the building while the civics are missing and
  restores it later, with messages (`CvPlayer.cpp:14498-14500`, `CvCity.cpp:20594-20600, 20661-20679`). Without
  the flag a built building keeps working after the civic is dropped.
- Building `CivicOption`: owning it makes ALL civics of that category available without their techs
  (`CvPlayer.cpp:7500-7502`, `8562-8563`).
- Unit `PrereqOrCivics`: training only (`CvPlayer.cpp:6570-6585`); existing units stay. Unit action outcomes can
  ask for a civic (`CvOutcome.cpp:383, 621, 711, 939`); event triggers too (`CvPlayer.cpp:23112-23122`);
  expressions can test "has civic" (`CvGameObject.cpp:1188-1189, 1290-1291`).
- Civic to building: `BuildingHappinessChanges` / `BuildingHealthChanges` (+N in each city that has the
  building), `BuildingProductionModifiers` (percent when building it), `BuildingCommerceModifiers` (percent
  commerce in each city with the building), `BuildingCommerceChanges` (untested), `SpecialBuildingNotRequireds`.
  Player-wide, applied on adoption, removed on leaving.
- The AI rates an enabling civic by the capital's value of the building (`CvPlayerAI.cpp:13749-13906`); a
  building enabled from two categories counts half so that choices do not oscillate (`13862-13877`).

SAFE: `PrereqOrCivics` on new buildings / units naming new civics (resolved in pass 3 / after civics).
RISK: forgetting `bRequiresActiveCivics` gives a permanent building for a one-turn civic visit; trap 5.

## 8. Saves and new civics in existing categories

Nothing civic-indexed is stored raw. Stored: the civic per option (`CvPlayer.cpp:20074-20077`, read with
allow-missing `18799`), the switch history (`20037-20041`, read `18696-18711`), forced civics per civic as a
name-mapped array (`CvGame.cpp:8312, 8602`), the two per-option counters (`19973-19974`). Each is translated through
the name tables (`CvTaggedSaveFormatWrapper.cpp:1366-1398, 4182-4202`: the saved index is looked up as a type
string with `getInfoTypeForString`). The AI keeps a timer, a threshold and per-PLAYER favourite-civic counters
(`CvPlayerAI.cpp:20379-20441`); its value cache is rebuilt, sized twice the civic count (`:308`). A leader's
favourite civic is a name in XML.

That is why the August round was wrong to call itself save-breaking: shifted indices do not matter, the 2024 save
finds its civics by name. REMOVING a civic is the delicate case: the current civic falls back to the initial one
(allow-missing plus the repair of section 6c, with no effect bookkeeping), forced-civic counts give a warning
only (`CvTaggedSaveFormatWrapper.cpp:3454-3459`), and the strictly read switch history is saved only by the
read order described in trap 1.

Appending from a module keeps all old indices, so index lists kept by Python in the save (Revolution
`CivicList`, `RevEvents.py:746-751`) stay right; Revolution re-records on a length change
(`Revolution.py:872-876`), DynamicCivNames does not check (trap 9).

SAFE: appending civics; old saves load and keep their civics (consistent with the bench loading the copy of the
user's save under the present 183 civics, `bench\out\r6d2b\bench.log:37, 56-58`, and with the civics the AI log
names for player 0). UNVERIFIED: removal after use (test G7).

## 9. Anything else

- `SetGlobalClassInfo` merges by `Type`: a new civic reusing a live `Type` silently merges into it (trap 6).
- One "new civic" popup per tech: with several civics on one tech only the last (highest category, then index)
  is offered (`CvTeam.cpp:5576-5590`).
- New civics on techs the player already owns are simply available after loading - no popup; AIs look at them at
  their next civic check (up to 25 turns, or the next tech).
- `iSharedCivicTradeRouteModifier` and `iAttitudeShareMod` reward running the SAME civic; with more civics per
  category fewer pairs share one - live sharing bonuses thin out a little.
- `CvPlot::calculateImprovementYieldChange` adds the `ImprovementYieldChanges` of ALL civics when it is asked
  without a player (`CvPlot.cpp:8110-8121`). Callers pass the plot owner, so this happens on unowned plots
  (`CvPlayerAI.cpp:15938-15940`, `CvUnitAI.cpp:25063-25065`): every new civic with an improvement line raises the
  AI's estimate of that improvement on unowned land a little. Minor.
- `processCivics` and `AI_civicValue` loop over all buildings, units, improvements, bonuses and terrains per
  civic. A switch is a one-off cost; the AI cost grows with the civic count (test G10).
- `changeReligionSpreadRate` asserts on a negative total (`CvPlayer.cpp:26763-26767`); `changeUpgradeAnywhere`
  expects at most 3 sources (`10043-10048`).
- Texts: the adoption message uses the option's and the civic's `Description` keys (`CvPlayer.cpp:14532`); a
  missing key shows the raw key.
- Python calls that hand a civic list to the DLL (`doRevolution`, `getCivicAnarchyLength`, `sendUpdateCivics`;
  `CyPlayer.cpp:554-558, 1724-1727`, `CyMessageControl.cpp:16-21`) must pass one civic per category: the DLL
  reads as many entries as there are categories. All callers in the tree build the list with
  `getNumCivicOptionInfos()`; new event Python must do the same.

SAFE: none of this blocks the round. RISK: only what the trap list says.
