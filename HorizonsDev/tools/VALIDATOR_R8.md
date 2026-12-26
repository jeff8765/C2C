# Round 8 validator - the rules

Written by `python content\r8\tools_wip\validate_r8.py --rules-md` from the rule table in `hz_validate_r8.py` (do not edit by hand). Levels: ERROR = must be fixed; WARN = fix or accept consciously; INFO = how the tool behaves. Every message carries its rule id.

The live validator (`tools\hz_validate.py` with its round-7 module) runs first and unchanged; round 8 adds to it: new file kinds and their tag corpora, the round-8 plan technologies and fixed Types as known references, the civic rules against CIVICS_PLAN_R8.tsv, and the rules below.

| id | level | rule | source |
|---|---|---|---|
| R8-G1 | ERROR | a module file is loaded only if its name, cut at the LAST "_CIV4", is exactly the loader's file root | ENGINE_FACTS_R8_SOCIETY 1.1; CvXMLLoadUtilitySet.cpp 593-1051 (LoadGlobalClassInfo paths); CvXMLLoadUtilitySetMod.cpp 288-321 |
| R8-G2 | ERROR | root / list / entry elements must be the loader's literal path, or nothing is read (no message) | ENGINE_FACTS_R7_TECH (a); CvXMLLoadUtilitySet.cpp 593-1051 (LoadGlobalClassInfo paths); CvXMLLoadUtilitySetMod.cpp 288-321 |
| R8-G3 | ERROR | file names Horizons_<B>_... / zDepend_Horizons_<B>_... of the folder's own batch | ROUND8_GUIDE 1.4 |
| R8-G4 | ERROR | Type prefix of the pack for the kind (<KIND>_HZ_<NAME>) | ROUND8_GUIDE 1.3 |
| R8-G5 | ERROR | a fixed Type is defined only by the batch the guide gives it to | ROUND8_GUIDE 1.3 / 5.2 |
| R8-G6 | ERROR | a fixed display name (stations, helpers, Preparedness, Purpose) is used exactly | ROUND8_GUIDE 5.2 |
| R8-G7 | ERROR | a display name differs from every name of the pack (rounds 1-7), of the round-8 plan and of the other round-8 batches (the mod's own names are checked by the live validator) | ROUND8_GUIDE 1.3 |
| R8-REF | INFO | round-8 plan technologies (TECH_PLAN_R8.tsv round 8, else TECH_DRAFT_R8.tsv) and the fixed Types of 1.3 / 5.2 are valid references in every batch; a technology only in the draft has no cost column (iCost not checked, WARN) | ROUND8_GUIDE 1.3, 2 |
| R8-V1 | ERROR | a victory is one of VICTORY_HZ_VOYAGE / _GARDEN / _CONCORD / _CHRONICLE, in batch DA | ROUND8_GUIDE 1.3 |
| R8-V2 | ERROR | a victory has a condition: an own condition tag or a building VictoryThreshold somewhere in the round (no condition = every team wins at turn 11) | ENGINE_FACTS_R8_ENDGAME 1b, 8a |
| R8-V3 | ERROR | iVictoryDelayTurns is 0 (a delay needs a spaceship launch) | ENGINE_FACTS_R8_ENDGAME 1b, 8a; ROUND8_GUIDE 5.1 |
| R8-V4 | ERROR | no bDiploVote, bTotalVictory, bConquest, bEndScore, bTargetScore on a round-8 victory | ENGINE_FACTS_R8_ENDGAME 3b, 8a; ROUND8_GUIDE 5.3 |
| R8-V5 | WARN | VictoryMovie only with a real movie art define | ENGINE_FACTS_R8_ENDGAME 8a |
| R8-V6 | ERROR | no VictoryPrereq on any round-8 building or project (the content must work with the victory switched off) | ROUND8_GUIDE 5.1 |
| R8-V7 | ERROR | a project is never a victory carrier: no VictoryThresholds / VictoryMinThresholds | ENGINE_FACTS_R8_ENDGAME 1b, 4c |
| R8-V8 | WARN | every staged station of a destiny carries the VictoryThreshold of its victory (iThreshold 1); no threshold on a building that is not a station | ROUND8_GUIDE 5.1 / 5.2 |
| R8-V9 | WARN | the Chronicle victory also asks three cities of legendary culture (CityCulture CULTURELEVEL_LEGENDARY, iNumCultureCities 3) | ROUND8_GUIDE 5.2 |
| R8-V10 | WARN | VictoryThresholds in a merge entry of a live building (safer on new buildings) | ENGINE_FACTS_R8_ENDGAME 8a |
| R8-B1 | ERROR | a marker (granted station) has iCost -1, no PrereqTech, bNeverCapture 1, bNukeImmune 1, a Help text | ROUND8_GUIDE 5.1; ENGINE_FACTS_R8_ENDGAME 8b |
| R8-B2 | WARN | a marker lists every Sol map category (the capital may be anywhere) | ENGINE_FACTS_R8_ENDGAME 8b |
| R8-B3 | ERROR | a finale is a World Wonder with iHurryCostModifier 10000, a MovieDefineTag, PrereqAmountBuildings naming the destiny's other stations (count 1) and bForceNoPrereqScaling 1 | ROUND8_GUIDE 5.1 |
| R8-B4 | WARN | a finale costs about 150,000 (100,000 to 200,000) | ROUND8_GUIDE 5.1 |
| R8-B5 | ERROR | a built station (and the helpers Foundry, Vigil) is a National Wonder that needs its two named thread capstones | ROUND8_GUIDE 5.2 |
| R8-B6 | WARN | station 1 sits on the technology the guide names | ROUND8_GUIDE 5.2 |
| R8-B7 | ERROR | a capstone is a National Wonder of its thread's batch, no ObsoleteTech, bNeverCapture 1, PrereqAmountBuildings of its own thread's buildings | ROUND8_GUIDE 4.3 |
| R8-B8 | WARN | a capstone carries exactly its tradition promotion (FreePromoTypes PROMOTION_HZ_TRADITION_<THREAD>) | ROUND8_GUIDE 4.3; ENGINE_FACTS_R8_UNITS 5.3 |
| R8-B9 | WARN | slots of the new specialists only on buildings of the batches named there | ROUND8_GUIDE 3 item 3 |
| R8-B10 | WARN | Preparedness sources only from the five threads (and YP / DF), constant amounts 2, 5 or 10 | ROUND8_GUIDE 3 item 4, 9.1 |
| R8-B11 | ERROR | DiploVoteType DIPLOVOTE_HZ_SOL_ASSEMBLY only on BUILDING_HZ_SOL_ASSEMBLY | ENGINE_FACTS_R8_ENDGAME 3b, 8c |
| R8-B12 | ERROR | a building merge entry (zDepend) restates GreatPeopleUnitType, PropertySpawnUnit, bFreshWater, iDCMAirbombMission where the live building has them | R7_TOOLS "Sparse merge entries"; memory c2c-merge-entry-losses |
| R8-B13 | WARN | iCost of a building outside Earth on a round-8 technology: table at cost_col x1 / NW x2 / WW x6 | ROUND8_GUIDE 1.4; survey\house_cost_rule.txt |
| R8-B15 | ERROR | no ImprovementYieldChanges on a building: read and shown in the help, but never applied | CvCity.cpp 5132-5140 (commented out); found by batch WT |
| R8-B16 | WARN | a capstone writes <FreePromoTypes> immediately before <MapCategoryTypes> (schema order) | C2C_CIV4BuildingsSchema.xml 1024 (coordinator) |
| R8-B14 | WARN | a destiny batch's space building has iHurryCostModifier 10000 | ROUND8_GUIDE 5.3 |
| R8-P1 | ERROR | AnyonePrereqProject is the tag (AnyoneProjectPrereq is the getter name) | ENGINE_FACTS_R8_ENDGAME 4b, 8d |
| R8-P2 | ERROR | no bSpaceship on a round-8 project | ENGINE_FACTS_R8_ENDGAME 8d |
| R8-P3 | ERROR | a project has a TechPrereq | ENGINE_FACTS_R8_ENDGAME 4b |
| R8-P4 | ERROR | PrereqProjects: each names a project and iNeeded >= 1 | ENGINE_FACTS_R8_ENDGAME 4b |
| R8-P5 | WARN | MapCategoryTypes decide which cities may build a project | ENGINE_FACTS_R8_ENDGAME 8d |
| R8-P6 | WARN | a project carries at least one effect of the engine's list | ROUND8_GUIDE 5.3; ENGINE_FACTS_R8_ENDGAME 4b |
| R8-P7 | WARN | iCost of a project = the cost table at its technology's cost_col x8 | ROUND8_GUIDE 1.4 |
| R8-P8 | WARN | a destiny batch has a chain of 3 projects PROJECT_HZ_<B>_..., team or world unique, each requiring the one before | ROUND8_GUIDE 5.3 |
| R8-VS1 | ERROR | the only new vote source is DIPLOVOTE_HZ_SOL_ASSEMBLY (batch DC) | ROUND8_GUIDE 1.3 |
| R8-VS2 | ERROR | a vote source is created by a building with its DiploVoteType | ENGINE_FACTS_R8_ENDGAME 3b, 8c |
| R8-VS3 | ERROR | iVoteInterval > 0 | ENGINE_FACTS_R8_ENDGAME 3b |
| R8-VS4 | WARN | the creating building has bForceTeamVoteEligible 1 | ENGINE_FACTS_R8_ENDGAME 8c |
| R8-VO1 | ERROR | no bVictory vote (it would win every diplomatic victory) | ROUND8_GUIDE 5.3; ENGINE_FACTS_R8_ENDGAME 3b |
| R8-VO2 | ERROR | every vote names a vote source in DiploVotes with bValid 1 | ENGINE_FACTS_R8_ENDGAME 8c |
| R8-VO3 | ERROR | a new source has at least one bSecretaryGeneral vote | ENGINE_FACTS_R8_ENDGAME 3b, 8c |
| R8-VO4 | ERROR | iPopulationThreshold 1-100, iMinVoters present | ENGINE_FACTS_R8_ENDGAME 3b |
| R8-VO5 | WARN | a resolution uses one of the engine's effect flags | ENGINE_FACTS_R8_ENDGAME 3b |
| R8-N1 | ERROR | a promotion has Description and Button (Sound: WARN) | ENGINE_FACTS_R8_UNITS 11.2 |
| R8-N2 | ERROR | a promotion qualifies for some unit combat (own UnitCombats or its line's UnitCombatPrereqTypes) - even a free one | ENGINE_FACTS_R8_UNITS 5.2, 11.2 |
| R8-N3 | ERROR | ranks of a line have iLinePriority 1..n without gaps | ENGINE_FACTS_R8_UNITS 5.2, 11.2 |
| R8-N4 | WARN | rank n > 1 names a rank n-1 as PromotionPrereq / PromotionPrereqOr1 | ENGINE_FACTS_R8_UNITS 11.2 |
| R8-N5 | ERROR | OnGameOptions of a line are not enforced: every rank repeats them | ENGINE_FACTS_R8_UNITS 5.2 |
| R8-N6 | WARN | an effect the AI values (AI_promotionValue) or AIWeightbyUnitCombatTypes | ENGINE_FACTS_R8_UNITS 5.4 |
| R8-N7 | WARN | batch NT defines all twenty PROMOTION_HZ_TRADITION_<THREAD> | ROUND8_GUIDE 1.3, 7 |
| R8-NL1 | ERROR | a promotion line has Description and Button | ENGINE_FACTS_R8_UNITS 11.2 |
| R8-NL2 | WARN | a promotion line has UnitCombatPrereqTypes and at least one rank | ENGINE_FACTS_R8_UNITS 5.2 |
| R8-NC1 | ERROR | a unit combat has Description and Button | ENGINE_FACTS_R8_UNITS 6 |
| R8-F1 | ERROR | iTGAIndex present, unique over live + staged, contiguous after the live maximum, at most 49 | ENGINE_FACTS_R8_FAITH 2.1 traps 1-4, 6.3 |
| R8-F2 | WARN | the religion has the guide's TGA index | ROUND8_GUIDE 8.1 |
| R8-F3 | ERROR | TechPrereq is a NEW technology (round-8 plan), one religion per technology | ENGINE_FACTS_R8_FAITH 2.3, 2.4, 6.3 |
| R8-F4 | ERROR | commerce lists hold 3 or 4 entries (gold, research, culture, espionage) | ENGINE_FACTS_R8_FAITH 6.1 |
| R8-F5 | ERROR | a missionary: a unit with ReligionSpreads of the religion and UNITAI_MISSIONARY | ENGINE_FACTS_R8_FAITH 6.3 |
| R8-F6 | ERROR | a shrine (building with ReligionType + GlobalReligionCommerce) listed in a UNIT_PROPHET merge entry <Buildings> | ENGINE_FACTS_R8_FAITH 6.1, 6.3 |
| R8-F7 | WARN | the Button has its _D.dds twin | ENGINE_FACTS_R8_FAITH 6.1 |
| R8-F8 | ERROR | no merge entry for a live religion or corporation | ENGINE_FACTS_R8_FAITH 2.1 |
| R8-FC1 | ERROR | a new corporation shares no PrereqBonus with a live one (competitors cannot share a city) | ENGINE_FACTS_R8_FAITH 4.2, 6.3; ROUND8_GUIDE 8.2 |
| R8-FC2 | WARN | two new corporations share a PrereqBonus (they compete) | ENGINE_FACTS_R8_FAITH 4.2 |
| R8-FC3 | ERROR | an HQ building with FoundsCorporation, reachable: a unit merge <Buildings>, its own iCost, or the corporation's TechPrereq | ENGINE_FACTS_R8_FAITH 6.2, 6.3 |
| R8-FC4 | WARN | an executive unit with CorporationSpreads of the corporation | ENGINE_FACTS_R8_FAITH 6.2 |
| R8-YS1 | ERROR | new specialists are exactly SPECIALIST_HZ_ENVOY / _ATHLETE / _WARDEN (batch YS) | ROUND8_GUIDE 1.3 |
| R8-YS2 | ERROR | Description, Civilopedia, Texture, Button; Yields <= 3, Commerces <= 4 entries | ENGINE_FACTS_R8_SOCIETY 9.3 |
| R8-YS3 | ERROR | GreatPeopleUnitType is a live great person unit | ENGINE_FACTS_R8_SOCIETY 3.2 |
| R8-YS4 | WARN | property sources on a specialist run once per specialist (megacities hire hundreds) | ENGINE_FACTS_R8_SOCIETY 2.3, 3.2 |
| R8-YS5 | WARN | some building of the round gives the specialist slots | ENGINE_FACTS_R8_SOCIETY 3.2 |
| R8-YP1 | ERROR | the only new property is PROPERTY_HZ_PREPAREDNESS (batch YP) | ROUND8_GUIDE 1.3, 9.1 |
| R8-YP2 | ERROR | bSourceDrain 1 (else the recalculation wipes the value) | ENGINE_FACTS_R8_SOCIETY 2.2, 9.2 |
| R8-YP3 | ERROR | every manipulator of the property itself names its GameObjectType | ENGINE_FACTS_R8_SOCIETY 2.2, 9.2 |
| R8-YP4 | ERROR | no propagators (plot spread is the expensive kind) | ROUND8_GUIDE 9.1; ENGINE_FACTS_R8_SOCIETY 2.3 |
| R8-YP5 | ERROR | FontButtonIndex given (the glyph is how every help line shows it) | ENGINE_FACTS_R8_SOCIETY 2.3, 9.2 |
| R8-YP6 | WARN | iAIWeight, AIScaleType, operational range and the display text keys given | ENGINE_FACTS_R8_SOCIETY 2.3, 9.2 |
| R8-YP7 | WARN | seven level buildings: two below zero, five above | ROUND8_GUIDE 9.1 |
| R8-YP8 | ERROR | a threshold building has no iCost | ENGINE_FACTS_R8_SOCIETY 9.1 |
| R8-YPM | ERROR | a merge entry for a live property holds Type + PropertyBuildings only, restates EVERY live row, and never PropertyManipulators (they would run twice) | ENGINE_FACTS_R8_SOCIETY 2.4, 9.1 |
| R8-YE1 | ERROR | an espionage mission has at least one effect field | ENGINE_FACTS_R8_SOCIETY 5.2 |
| R8-YE2 | WARN | every field the live base template writes, iCost in the live range | ENGINE_FACTS_R8_SOCIETY 9.5 |
| R8-W1 | WARN | a new improvement is named by a build (the AI only considers improvements with one) | ENGINE_FACTS_R8_WORLD Q4 |
| R8-W2 | ERROR | an improvement merge entry holds Type + TerrainMakesValids / FeatureMakesValids / BonusTypeStructs only, and restates the live PropertyManipulators verbatim where they exist | ENGINE_FACTS_R8_WORLD 3.4; ENGINE_FACTS_R7_BONUS T5 |
| R8-W3 | ERROR | a build has iTime below 10000 (the fastest-build search starts there) | ENGINE_FACTS_R8_WORLD Q4 |
| R8-W4 | WARN | a build is given to some unit (Builds of a staged unit or a unit merge entry) | ENGINE_FACTS_R8_WORLD Q4, 3.1 |
| R8-W5 | ERROR | a new route is named by a build (RouteType) | ENGINE_FACTS_R8_WORLD Q4, 3.7 |
| R8-W6 | WARN | a new route's iValue differs from the live routes' values (AI tie problem) | ENGINE_FACTS_R8_WORLD Q4, 3.7 |
| R8-W7 | ERROR | a non-wonder feature: FEATURE_HZ_<NAME> without _PLATY_, iAppearance -1, no bCanGrowAnywhere | ENGINE_FACTS_R8_WORLD Q7, 3.3 |
| R8-W8 | ERROR | a spawn names a unit that has MapCategoryTypes, and a PlayerType | ENGINE_FACTS_R8_WORLD 3.8; ENGINE_FACTS_R8_UNITS 3.2 trap 2 |
| R8-W9 | WARN | a new terrain is accepted only with its uninstall step (a save holding it is refused) | ENGINE_FACTS_R8_WORLD 3.5 |
| R8-U1 | ERROR | every new unit has MapCategoryTypes (empty = anywhere) | ROUND8_GUIDE 6; ENGINE_FACTS_R8_UNITS 3.2 trap 2 |
| R8-U2 | ERROR | no off-map category (GALACTIC ...) on a unit | ENGINE_FACTS_R8_UNITS 3.2 trap 2 |
| R8-U3 | ERROR | a unit merge entry restates <FormationType>FORMATION_TYPE_DEFAULT</FormationType> and CivilizationNames, ExtraHoverText, iAttackCombatModifier, iDefenseCombatModifier where the live unit has them | R7_TOOLS "Sparse merge entries"; ENGINE_FACTS_R8_UNITS 3.2 trap 1 |
| R8-U4 | WARN | a unit has UnitAIs; a role the AI never trains (MERCHANT, ENGINEER ...) is human-only | ENGINE_FACTS_R8_UNITS 10 |
| R8-U5 | WARN | a space unit has SubCombatTypes (else it qualifies for one promotion) | ENGINE_FACTS_R8_UNITS 3.2 trap 9 |
| R8-U6 | WARN | unit iCost within half to twice the median unit cost of its column | ROUND8_GUIDE 1.4; content\r8\cost_levels_r8.tsv |
| R8-U7 | WARN | a unit has FormationType | ENGINE_FACTS_R8_UNITS 11.1 |
| R8-C1 | ERROR | the round-7 civic rules (option, default civic, tags, live Types only) applied to VP / VA / VB against CIVICS_PLAN_R8.tsv | ROUND8_GUIDE 10; ENGINE_FACTS_R7_CIVIC |
| R8-C3 | WARN | a round-8 civic names a Type of another round-8 batch: resolved in pass 3, so only if that batch is installed too | ENGINE_FACTS_R7_CIVIC trap 5; coordinator 2026-11-15 |
| R8-C2 | ERROR | the only new civic option is CIVICOPTION_HZ_PURPOSE (batch VP) | ROUND8_GUIDE 1.3, 10 |
| R8-T1 | ERROR | techs_<B>.tsv holds exactly the batch's technologies of TECH_PLAN_R8.tsv (FA / FB: their proposed founding technologies), each once | ROUND8_GUIDE 1.4, 2; ROUND7_GUIDE "Files per thread batch" |
| R8-T2 | ERROR | four texts per technology (TXT_KEY_<T>, _PEDIA, _QUOTE, _STRATEGY); the name is the plan's | ROUND7_GUIDE "Files per thread batch" |
| R8-A1 | ERROR | every picture the batch's XML points at (ArtDefineTag ART_DEF_BUILDING_HZ_X -> hz_x icon, MovieDefineTag -> splash, Horizons button / event paths -> that id) has its row in art_<B>.tsv; every technology an icon | ROUND8_GUIDE 14 |
| R8-A2 | WARN | every icon / splash / event / promo row of art_<B>.tsv is an id the XML points at | ROUND8_GUIDE 14 |
| R8-A3 | ERROR | art rows: id hz_<lower case>, kind icon / splash / event / promo / glyph / reskin / model / portrait / flag, each (id, kind) once | ROUND8_GUIDE 14 |
| R8-R1 | WARN | a re-home row the acceptance rule refuses stays where it is (rehome_all_r8.tsv) | DECISIONS_R8 "Re-homes: the acceptance rule" |
| R8-S1 | ERROR | the round-7 story rules for ZD-ZG: Type EVENTTRIGGER_HZ_<B>_E<nn>_<NAME>, choices _1.._3, PythonCanDo hzCrescendoStoryTurn, iWeight -1, not recurring, one technology of a thread the batch tells with era <nn>, ObsoleteTechs the gateway two eras later, a free choice, no iTechPercent, three per thread (WARN) | ROUND8_GUIDE 11; ROUND7_GUIDE "Stories" |
| R8-H1 | ERROR | a heritage file is loaded only when named exactly HeritageInfos.xml (one per folder) | ENGINE_FACTS_R8_SOCIETY 1.1; ENGINE_FACTS_R8_FAITH 5 |
| R8-N8 | WARN | TechPrereq TECH_DUMMY on a promotion: free grants skip the technology, so it can be given but never earned (live pattern) | ENGINE_FACTS_R8_UNITS 5.2; CvUnit.cpp 19681-19684 |

## Commands

    python HZ\tools\validate_r8.py HZ\staging\<B> [--no-weave]     one batch (about 20 s; the old command
                                                     content\r8\tools_wip\validate_r8.py forwards here)
    python HZ\tools\validate_all_r8.py                                    every staged round-8 batch ->
                                                     content\r8\tools_wip\VALIDATE_ALL_R8.md
    python HZ\tools\validate_r8.py --rules | --rules-md            this table
    python HZ\content\r8\research\coordinator\names_r8.py "Name" | TYPE | TYPE="Name" | --batch <B> [--mine <B>]
    python HZ\tools\r8_selftest.py [--good | --case <text>]        the proof (fixtures\)
    python HZ\tools\hz_r8.py status                               plan, civics plan, staged batches
    python HZ\tools\rehome_check_r8.py TYPE TECH_HZ_X | --table <tsv> | --all
                                                     re-home verdicts with the round-8 plan (--all -> rehome_all_r8.tsv)

Also accepted for round-8 files (coordinator's decisions of 2026-11-15): hooks defined in
`staging\DA\Python\wrappers_DA.py`; the prefix `UNIT_SUBDUED_HZ_` (batch WA: live Python finds subdued animals by it);
`TechPrereq TECH_DUMMY` on `PROMOTION_HZ_TRADITION_*` only (R8-N8); round 7's installed categories (Justice, Foreign
Affairs) are LIVE categories for round-8 civics; no splash WARN for culture wonders and headquarters (none live).

## How it runs

`validate_r8.py` imports the live validator (`HZ\tools\hz_validate.py`, `hz_validate_r7.py`, `hz_r7.py`) read-only and
runs its `main()` in the same process. Nothing under `HZ\tools` is changed; every addition is a patch in
`validate_r8.py`:

* **kinds**: the file roots of `hz_r8.KINDS8` (from the DLL's `LoadGlobalClassInfo` calls) are added to the live
  validator's suffix table; new kinds get a tag corpus from the live files (core + switched-on modules, file name cut at
  the last `_civ4`), so a misspelt tag is still an error; tags the DLL reads but live entries use fewer than twice are
  accepted per kind with their source (`_ENGINE_OK8`: CvVictoryInfo::read, CvVoteSourceInfo::read, CvProjectInfo::read,
  CvVoteInfo::read, the facts files' templates);
* **references**: round-8 technologies (plan rows of round 8, else the draft; plus technologies a batch proposes in its
  own `techs_<B>.tsv` - FA / FB founding technologies - with a WARN until the plan holds them) are known technologies
  with era and cost column; the fixed Types of guide 1.3 / 5.2 count as staged by their owner batch, so references to
  them are no errors (but a civic naming one is - civic trap 5); enum strings the DLL defines for property XML
  (`CvEnums.h` AISCALE_, GAMEOBJECT_, RELATION_, ATTRIBUTE_, PROPERTYSOURCE_ / _INTERACTION_ / _PROPAGATOR_) are known;
* **civics** of VP / VA / VB: the round-7 civic rules run against `CIVICS_PLAN_R8.tsv` with VP's option
  `CIVICOPTION_HZ_PURPOSE`; their messages carry R8-C1;
* **false alarms of the live validator on round-8 files** are dropped, each for a stated reason (the rule that checks
  the case properly in brackets): "Type already exists / must start with" for merge entries of live PROPERTY_ /
  IMPROVEMENT_ Types (R8-YPM, R8-W2); the round-6 natural-wonder rules for FEATURE_HZ_ features (R8-W7); "no
  PrereqTech" on markers and on buildings of a religion or corporation (gated by them, FAITH 1.3 / 4.3); "no iCost" on
  buildings a great person builds - shrines, headquarters (R8-F6, R8-FC3 check that some unit lists them); tag paths
  of integer expressions below `iAmountPerTurn` (IntExpr.cpp 40-308); unreferenced texts of plan technologies (the
  weave's tech file reads them); "English name also used by X in staging" when both entries name ONE text key (a vote
  source and its building, an improvement and its build, a religion and its technology); the cost table for iCost -1
  (unbuildable: R8-B1, R8-YP8).

## Costs (brief item c)

* Earth-only buildings: the live check at the technology's cost column (ERROR) - for round-8 technologies the plan's
  `cost_col`; while only the draft exists there is no cost column and the live validator says "iCost not checked"
  (WARN). Today the plan has no round-8 row: costs on round-8 technologies are unchecked until it has.
* Other buildings on round-8 technologies: R8-B13 (WARN) with the same table; finales are exempt (R8-B4).
* Projects: R8-P7, table x8 (WARN). Units: R8-U6, the live unit cost range of the column from `cost_levels_r8.tsv`.

## Not covered yet (open)

* The round-7 TABLE checks (`techs_<B>.tsv`, `art_<B>.tsv`, `rehome_<B>.tsv`, `gp_names_<B>.tsv`, `hints_<B>.json`) are
  bound to the round-7 batch codes in `hz_r7.BATCHES` and do not run for round-8 batches.
* Stories ZD ZE ZF ZG get the generic event checks only (not the round-7 story rules with `hzCrescendoStoryTurn`).
* Glyph cells painted in both font files (FAITH 6.3, SOCIETY 9.2): the font files are core art, not checked.
* A religion's founding technology being a `bGlobal` leaf: the technology XML is the weave's; checked only as "a
  technology of the round-8 plan / proposed by the batch" (R8-F3).

