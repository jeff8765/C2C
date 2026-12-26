# Batch PJ - projects, great-person names, loading-screen hints

## Files

| file | content |
|---|---|
| `Modules\Horizons\Horizons_PJ_CIV4ProjectInfo.xml` | 10 projects (`PROJECT_HZ_*`), Renaissance to Transhuman |
| `Modules\Horizons\zDepend_Horizons_PJ_CIV4UnitInfos.xml` | 165 great-person names, as merge entries on 12 existing great-person units (Type + UniqueNames only) |
| `Modules\Horizons\Horizons_PJ_CIV4Hints.xml` | 40 hints, `TXT_KEY_HZ_PJ_HINT_1..40` |
| `XML\GameText\Modules\Horizons\Horizons_PJ_CIV4GameText.xml` | 225 keys: 20 project keys (name + pedia), 165 names, 40 hints |
| `art_requests_PJ.tsv` | 20 rows: icon + splash for each project |
| `gp_names_PJ.tsv` | catalogue list of the 165 names (unit, name, years, who) |

Validator: `staging\PJ` -> ERRORS: 0, WARNINGS: 0. Whole `staging` tree -> ERRORS: 0, WARNINGS: 6 (all six belong to batch LD:
four Culturally-Linked-Starts coordinate lines and two leader/great-person same-person notes; none from PJ).
The 165 names were also checked against every English text of the other staged batches (no match).

## Decisions the coordinator should know

1. **Project Strategy text dropped from the XML.** `CvInfoBase::read` reads `<Strategy>` for every info class (CvInfos.cpp:179) and the
   project pedia shows it, but no live project uses the tag, so the validator rejects `ProjectInfo/Strategy` (binding rule: only tags live
   content of the same kind uses). The ten strategy sentences are kept below; if the validator whitelist is widened, add
   `<Strategy>TXT_KEY_PROJECT_HZ_<X>_STRATEGY</Strategy>` to each project and the keys to the text file.
2. **Great-person names ship as a module merge file, not a core patch.** A module UnitInfo whose Type already exists is merged into the
   core entry (no `bForceOverwrite`), `copyNonDefaults` keeps every core tag, and UniqueNames are appended (details in Part 2). The
   `zDepend_` prefix only tells `hz_validate.py` that the file patches existing Types; the game loads it by its `CIV4UnitInfos.xml`
   suffix. This departs from the `Horizons_<BATCH>_<suffix>` naming on purpose. Nothing for the installer to do beyond copying the
   module folder; revert = delete the file.
3. **Art.** Projects reference their button directly (`<Button>Art/Interface/Buttons/Horizons/hz_<id>.dds</Button>`, the way live
   projects reference theirs) and their splash through `<MovieDefineTag>ART_DEF_MOVIE_HZ_<ID></MovieDefineTag>`, which needs a
   `MovieArtInfo` row with `<Path>Art/Movies/Horizons/hz_<id>.dds</Path>` in the generated `Horizons_CIV4ArtDefines_Movie.xml`
   (same form as wonders). `art\build_art.py` currently reads building / unit / event manifests only; it must also read
   `art_requests_PJ.tsv`. No art-define file is staged by PJ.

## Project strategy sentences (not in the XML, see decision 1)

- `TXT_KEY_PROJECT_HZ_TRANSIT_OF_VENUS_STRATEGY`: A cheap world project that raises research in every city you own. Race for it as soon as Heliocentrism arrives, because only one civilization can complete it.
- `TXT_KEY_PROJECT_HZ_CASSINI_SURVEY_STRATEGY`: A team project: every civilization may map its own lands. It lowers maintenance in all your cities and adds a little gold, so it pays off most for a wide empire.
- `TXT_KEY_PROJECT_HZ_PRIME_MERIDIAN_CONFERENCE_STRATEGY`: A world project that makes many cities cheaper to run and adds some gold. Worth most to a large empire whose upkeep is driven by its number of cities.
- `TXT_KEY_PROJECT_HZ_TRANSCONTINENTAL_TELEGRAPH_STRATEGY`: A team project that strengthens espionage and adds a little gold in all your cities. Copper Ore speeds its construction. Build it before the spy wars of the industrial age begin.
- `TXT_KEY_PROJECT_HZ_SMALLPOX_ERADICATION_STRATEGY`: A world project that makes every city in the world healthier, and yours a little more so. Build it when your cities are growing faster than their health can keep up.
- `TXT_KEY_PROJECT_HZ_NUBIAN_MONUMENTS_CAMPAIGN_STRATEGY`: A world project that raises culture in all your cities and makes your people a little happier. A good choice for a cultural civilization in the age of mass tourism.
- `TXT_KEY_PROJECT_HZ_GEOPHYSICAL_YEAR_STRATEGY`: A world project that raises research in all your cities. Aluminum Ingots speed its construction, and it is a strong prize for whoever reaches Satellites first.
- `TXT_KEY_PROJECT_HZ_SUBMARINE_CABLE_RING_STRATEGY`: A world project that raises gold, and a little espionage, in all your cities. Fiber Optic Cables speed its construction.
- `TXT_KEY_PROJECT_HZ_SEED_BANK_PARTNERSHIP_STRATEGY`: A world project that makes your cities healthier and gives every city in the world a little health too. Useful for the large, crowded cities of the late game.
- `TXT_KEY_PROJECT_HZ_SPACEGUARD_SURVEY_STRATEGY`: A team project that raises research and a little happiness in every city as the sky is mapped; the Spaceguard wonder later turns the watch into a shield. Aluminum Ingots speed its construction. (Rewritten in review R2.)

---

# PJ part 1 - projects: research notes and design

## How projects work (DLL source HZ\engine\c2c\Sources, this build)

**Reading** - `CvProjectInfo::read` (CvInfos.cpp 17027). `CvInfoBase::read` first reads Type, Description, Civilopedia,
Help, **Strategy**, Button. Project-specific tags: VictoryPrereq, TechPrereq, iMaxGlobalInstances / iMaxTeamInstances
(default -1), iCost, iNukeInterception, iTechShare, iGlobalMaintenanceModifier, iDistanceMaintenanceModifier,
iNumCitiesMaintenanceModifier, iConnectedCityMaintenanceModifier, EveryoneSpecialUnit, EveryoneSpecialBuilding,
bSpaceship, bAllowsNukes, MovieDefineTag, BonusProductionModifiers, VictoryThresholds, VictoryMinThresholds,
iVictoryDelayPercent, iSuccessRate, CreateSound, iWorldHappiness, iGlobalHappiness, iWorldHealth, iGlobalHealth,
iWorldTradeRoutes, bTechShareWithHalfCivs, iInflationModifier, CommerceModifiers (positional gold / research /
culture / espionage), PrereqProjects, Categories, MapCategoryTypes, AnyonePrereqProject.

**Live usage** (25 core projects, nothing in modules). Used at least twice, so allowed by the validator:
BonusProductionModifiers, CommerceModifiers, EveryoneSpecialBuilding, iGlobalHappiness, iGlobalHealth,
iGlobalMaintenanceModifier, iNukeInterception, iNumCitiesMaintenanceModifier, iWorldHealth, PrereqProjects,
iMaxGlobalInstances, iMaxTeamInstances, MovieDefineTag, the spaceship / victory tags. Used once only (not allowed):
iWorldHappiness, iWorldTradeRoutes, iTechShare, iSuccessRate. Never used: Strategy, Help, the distance / connected
maintenance modifiers, inflation, EveryoneSpecialUnit, bAllowsNukes, CreateSound.

**Effects** - `CvTeam::processProjectChange` (CvTeam.cpp 4510), applied when the count rises:
- team-wide (every alive player of the completing team): iGlobalHappiness, iGlobalHealth (as "project happiness /
  health" added in every city), iGlobalMaintenanceModifier (player maintenance modifier, added to every city's
  maintenance modifier), iNumCitiesMaintenanceModifier, CommerceModifiers (player `CommerceRateModifierfromBuildings`,
  i.e. +X percent of that commerce in every city - the same channel as a building's GlobalCommerceModifiers),
  iNukeInterception (team).
- world-wide (every alive player in the game, builder included): iWorldHappiness, iWorldHealth, iWorldTradeRoutes.
- EveryoneSpecialBuilding: `CvGame::makeSpecialBuildingValid` - unlocks a SpecialBuilding class (bValid 0) for all.
  **All five bValid-0 special buildings in CIV4SpecialBuildingInfos.xml are already unlocked by a live project**
  (Hubble, cloned mammal, ISS, ITER, IMF), so the tag has nothing left to unlock without new SpecialBuilding and
  building content. Not used.
- Negative maintenance modifiers are fine: `getModifiedIntValue` turns -10 into x100/110; the help text uses a signed
  `%D1`. Live projects only use positive values (as the upkeep of missile defences); live buildings use negatives.
- Effects are applied only to players alive at completion (iChange > 0 branch); `CvTeam::read` re-runs it on load.

**Team vs world** - `isWorldProject` = iMaxGlobalInstances != -1, `isTeamProject` = iMaxTeamInstances != -1.
Live convention: world projects (one in the game) are the scientific / humanitarian / cultural undertakings
(Internet, Encyclopedia, Evolution, Hubble, genome, cancer, longevity, IMF, Eden); team projects (one per team, every
team may build its own) are defences, space and national infrastructure (SDI, AA, laser, railgun, Apollo, ISS, ITER,
spaceship parts). PJ follows that: national works are team projects, international collaborations world projects.

**AI** - `CvCityAI::AI_projectValue` counts nuke interception, tech share, victory, prereq chains, global happiness /
health, commerce modifiers and world happiness / health / trade routes. **It ignores every maintenance modifier.** So
each PJ project with a maintenance effect also carries a commerce modifier, or the AI would never build it.

**Cost** - `CvPlayer::getProductionNeeded(ProjectTypes)`: iCost x game-speed hammer percent x CreatePercent of the
TECH's era x BUILDING_PRODUCTION_PERCENT, plus AI handicap (AIWorldCreatePercent / AICreatePercent + per-era).
Buildings use the CURRENT era's ConstructPercent; every era has Create = Construct = 100, so the two scale alike.
Projects ignore the REALISTIC_BUILDING_COST option and building cost modifiers; bonus production modifiers and the
player's project production modifier apply (`CvCity::getProductionModifier(ProjectTypes)`). The pedia divides by
PROJECT_PRODUCTION_PERCENT (100). **House rule found: every live project costs exactly 8 x cost_base[grid X of its tech]**
(Encyclopedia x57 515x8 = 4120, Internet x87 1845x8 = 14760, SDI x88 1925x8 = 15400, Nanomorphics x118 6655x8 = 53240,
all 25 match), while same-column World Wonders cost 6 x cost_base (survey medians). PJ uses the 8x rule exactly.

**Art** - Button is a plain path on the project itself (no ArtDefineTag; some live ones use atlas syntax). On
completion `CvEventManager.onProjectBuilt` opens `showWonderMovie` with movie type 2; `CvWonderMovieScreen` reads
`getMovieArtDef()` and shows the MovieArtInfo path - `.bik` plays, `.dds` is shown as a still. 8 of 25 live projects
have one. PJ gives all ten a splash.
- Buttons: `Art/Interface/Buttons/Horizons/hz_<name>.dds` written straight into the project XML (validator whitelists the dir).
- Splash: `<MovieDefineTag>ART_DEF_MOVIE_HZ_<NAME></MovieDefineTag>` -> needs a `MovieArtInfo` with
  `<Path>Art/Movies/Horizons/hz_<name>.dds</Path>` in the generated `Horizons_CIV4ArtDefines_Movie.xml`
  (XSD-validated; same form build_art.py already writes for wonders). `<NAME>` = Type without `PROJECT_HZ_`.
  build_art.py only collects building / unit / event manifests today; it needs to read `staging\PJ\art_requests_PJ.tsv`
  (10 icon + 10 splash rows) and emit the 10 MovieArtInfo entries. No building art define is needed.

**Display** - city build list and hover use `CvGameTextMgr::setProjectHelp` (lists every tag PJ uses: maintenance,
nuke interception, health / happiness, world health, commerce "in all cities"). Pedia: `PediaProject.py` shows name with
"World Project / Team Project - Max. N", cost, tech, a **Strategy** panel (`getStrategy()`), the help text, and History
(Civilopedia). Live projects have no Strategy, so that panel is empty for all of them.

**Python by name** - only `PROJECT_EDEN_PROJECT` (CvEventManager terraforming) and `PROJECT_APOLLO_PROGRAM`
(CvVictoryScreen); TestCode.py debug loops all projects; CvInfoScreen loops generically. Nothing needs updating.

## Validator gaps for projects (not edited)
1. `<Strategy>` is read by CvInfoBase and displayed by PediaProject.py, but no live project uses it, so the path rule
   rejects it. The 10 `_STRATEGY` keys are therefore written but unreferenced (10 WARN "text key is not referenced").
   Options: (a) whitelist `ProjectInfo/Strategy` in the validator and add `<Strategy>TXT_KEY_PROJECT_HZ_<X>_STRATEGY</Strategy>`
   after `<Civilopedia>` in each entry (my recommendation - the pedia then shows them); (b) delete the 10 keys.
2. No cost check for projects (the cost table is buildings only); the 8 x cost_base rule above could be added.
3. No check that EveryoneSpecialBuilding names a bValid-0 class not already unlocked.
4. Generated art prefixes are accepted without cross-checking an art request row.

## Design table

| Type | name | tech (x, era) | iCost | scope | effect |
|---|---|---|---|---|---|
| PROJECT_HZ_TRANSIT_OF_VENUS | Transit of Venus Expeditions | Heliocentrism (54, Renaissance) | 3640 | world | +10 percent research in all cities |
| PROJECT_HZ_CASSINI_SURVEY | Cassini Survey | Enlightenment (56, Renaissance) | 3960 | team | -5 maintenance modifier in all cities, +5 percent gold |
| PROJECT_HZ_PRIME_MERIDIAN_CONFERENCE | Prime Meridian Conference | Railroad (63, Industrial) | 5240 | world | -10 number-of-cities maintenance modifier, +5 percent gold |
| PROJECT_HZ_TRANSCONTINENTAL_TELEGRAPH | Transcontinental Telegraph | Telegraph (65, Industrial) | 5680 | team | +10 percent espionage, +5 percent gold; Copper Ore +50 percent build speed |
| PROJECT_HZ_SMALLPOX_ERADICATION | Smallpox Eradication Programme | Modern Health Care (79, Atomic) | 10240 | world | +1 health in every city in the world, +1 more in the builder's |
| PROJECT_HZ_NUBIAN_MONUMENTS_CAMPAIGN | Nubian Monuments Campaign | Tourism (79, Atomic) | 10240 | world | +10 percent culture, +1 happiness in all cities |
| PROJECT_HZ_GEOPHYSICAL_YEAR | International Geophysical Year | Satellites (81, Atomic) | 11280 | world | +10 percent research; Aluminum Ingots +50 percent |
| PROJECT_HZ_SUBMARINE_CABLE_RING | Submarine Cable Ring | Cloud Computing (89, Information) | 16040 | world | +10 percent gold, +5 percent espionage; Fiber Optic Cables +100 percent |
| PROJECT_HZ_SEED_BANK_PARTNERSHIP | Millennium Seed Bank Partnership | Accelerated Germination (106, Nanotech) | 33160 | world | +2 health in own cities, +1 in every city in the world |
| PROJECT_HZ_SPACEGUARD_SURVEY | Spaceguard Survey | Planetary Defenses (119, Transhuman) | 55240 | team | +10 percent research, +1 happiness in all cities; Aluminum Ingots +50 percent (review R2: nuke interception removed; pedia now about the survey, the FW Spaceguard wonder owns deflection) |

None of the ten techs carries a live project. Envelope: Encyclopedia (x57) research 15 + tech share; Evolution (x59)
gold 10 research 15 health 1 happy 1; Human Genome (x84) health 1 world health 1 research 10; Internet (x87) 10/10/10 +
world trade route; Cure for Cancer (x95) health 2 happy 1 world health 2; Longevity (x105) 25/10/10 + 4 health / happy;
Laser defences (x106, team) interception 15 with a +5 maintenance penalty. Every PJ project is at or below those.

Names checked against the 25 projects, all_building_names.txt and hz_names.json (validator passes). Thematic
neighbours worth knowing: Metric System WW (Statistics x62) - that is why the Renaissance survey is the Cassini map
and not the metre survey; Morse Code WW and Telegraph Station on Telegraph; Abu Simbel WW (Ancient; the campaign is
about its rescue); Svalbard Global Seed Vault WW (Genetics x84, Horizons) and Fast-Cycle Seed Loft (same tech as the
seed bank); Asteroid Deflection System NW (x95) and Planetary Defense Command (x119, same tech as Spaceguard).

PrereqProjects not used: it requires the TEAM to own the prerequisite, which would lock everyone else out of a chain
built on world projects.

## Unsure
- Strategy keys (see gap 1) - lead's call.
- Spaceguard's nuke interception was replaced in review R2 by +10 percent research (team), in step with the FW Spaceguard
  wonder (deflection, all-city defence). Espionage effects are dead weight with the No Espionage option.
- Pedia facts I hedged: Transit of Venus distance ("close to 150 million kilometres"), Cassini (no sheet count given),
  seed bank partner count ("around a hundred countries"), SEA-ME-WE 3 completion "in 2000".

---

# PJ part 2 - great-people names

## Where the lists live
- All 11 named great-person units are in core `Assets/XML/Units/U_Land_CIV4UnitInfos.xml`, tag
  `<UniqueNames><UniqueName>TXT_KEY_GREAT_PERSON_<NAME></UniqueName>...</UniqueNames>`; 1,239 names, all keys
  `TXT_KEY_GREAT_PERSON_*`. No module adds names (the only module re-declaration of a GP unit,
  `Alt_Timelines/Megafauna/zDepend_Megafauna_CIV4UnitInfos.xml`, adds `Buildings` to UNIT_GREAT_HUNTER).
- 12 units are great people (`GreatPeopleUnitType` in specialists / buildings / traits). **UNIT_GREAT_DETECTIVE
  (Great Sleuth specialist) had no UniqueNames at all**, so every Great Detective was born nameless.
- UNIT_GREAT_FARMER (NotSoGood/AnimalPlacing module) is a buildable unit, not born from GP points; left alone.

## Gaps found
Thin types: Detective 0, Spy 32 (5 of them fictional: Austin Powers, James Bond, Jason Bourne, Maxwell Smart, Spy Vs Spy),
Statesman 44 (mostly US / USSR / Israel / ancient Greece), Doctor 60, Admiral 69, Hunter 71 (about half are deities).
Women are rare everywhere (e.g. scientists: Hypatia, Marie Curie, Rosalind Franklin, Merit Ptah, Jang Geum, Diane Fossey,
Elizabeth Blackwell). Under-represented: sub-Saharan Africa, Latin America, South-East Asia, Indigenous Americas,
pre-modern China / Japan outside generals.

## Delivery: module file (no core edit)
`Modules/Horizons/zDepend_Horizons_PJ_CIV4UnitInfos.xml` - 12 entries, each only `Type` + `UniqueNames`.
DLL evidence (HZ/engine/c2c/Sources, the installed build):
- `CvXMLLoadUtilitySet.cpp:1624-1636` (SetGlobalClassInfo): a module entry whose Type already exists is read into a new
  object, then `pClassInfo->copyNonDefaults(old)` unless `bForceOverwrite`, and replaces the old object.
- `CvUnitInfo.cpp:4995ff` copyNonDefaults takes every tag left at its default from the core entry, so a names-only entry
  keeps all core stats; `CvUnitInfo.cpp:5856-5868` ("we want to keep all of them") appends the module's UniqueNames to the
  core list via `CvXMLLoadUtilityModTools::StringArrayExtend` (`CvXMLLoadUtilityModTools.cpp:40-115`: old names first,
  new ones after, exact duplicates dropped). For the Detective (core list empty) the module list simply stands.
- Live precedent: `zDepend_Megafauna_CIV4UnitInfos.xml` re-declares UNIT_GREAT_HUNTER with only Type + Buildings in a
  loaded module (Alt_Timelines/Megafauna, bLoad 1). No loaded module re-declares any GP unit with `bForceOverwrite`.
- Birth (`CvUnit.cpp:377-394`): while `getUnitCreatedCount(unit) < getNumUnitNames()`, a random start index is taken and
  the first name whose translated text is not yet in the game-wide born list (`isGreatPersonBorn`) is used. Names are
  unique per game across all types, so duplicates of other types' names would just be skipped; none exist here.
- The `zDepend_` prefix is only a naming convention (the DLL never tests it); it is what makes `hz_validate.py` treat the
  file as a patch of existing Types instead of reporting "Type already exists". The file still ends in
  `_CIV4UnitInfos.xml`, so the module loader picks it up by suffix like the Megafauna one. It deviates from the
  `Horizons_<BATCH>_<suffix>` naming rule on purpose.

**Installer:** nothing special - copy the file with the rest of `Modules/Horizons`. Revert = delete it.

## Text
165 keys `TXT_KEY_GREAT_PERSON_HZ_<NAME>` (the core pattern plus `HZ_` so no key can collide with a core key, even an
unused one), English = the name. Delivered in `scratchpad/pj/text_names.xml` for the lead to merge into
`Horizons_PJ_CIV4GameText.xml`. Because the zDepend file references every key, the validator reports no
"unreferenced key" warning.

## Counts (before -> added -> after)
| unit | before | added | after |
|---|---|---|---|
| UNIT_PROPHET | 130 | 13 | 143 |
| UNIT_ARTIST | 213 | 12 | 225 |
| UNIT_SCIENTIST | 153 | 16 | 169 |
| UNIT_MERCHANT | 102 | 14 | 116 |
| UNIT_GREAT_ENGINEER | 109 | 14 | 123 |
| UNIT_GREAT_GENERAL | 256 | 11 | 267 |
| UNIT_GREAT_ADMIRAL | 69 | 13 | 82 |
| UNIT_GREAT_HUNTER | 71 | 11 | 82 |
| UNIT_GREAT_SPY | 32 | 15 | 47 |
| UNIT_DOCTOR | 60 | 15 | 75 |
| UNIT_GREAT_STATESMAN | 44 | 16 | 60 |
| UNIT_GREAT_DETECTIVE | 0 | 15 | 15 |
| total | 1239 | 165 | 1404 |

66 of the 165 are women; regions favoured: China, Japan, India, the Islamic world, Africa, Latin America,
Indigenous North America. All dead; all known for work before about 1950 (a few lived past it: Locard, Meitner,
Visvesvaraya, Gilbreth, Lamarr, Nancy Wake, Virginia Hall, Pujol, Wu Lien-teh, Eleanor Roosevelt, Perkins, Kollontai,
Delia Akeley, Kenneth Anderson, Umm Kulthum, Edith Clarke, Kimbangu, Corbett).

## Checks
`scratchpad/pj/names_build.py` (also generates the files): ASCII, no duplicates in the list, none equal (normalised,
case-insensitive) to any existing GP name, to any English text value in the mod, or to any `hz_names.json` name.
First pass caught 4 collisions with existing hero / unit names (Jose Rizal, Florence Nightingale, Trieu Thi Trinh,
Jose de San Martin), replaced by Andres Bello, Clara Barton, Bai Qi, Antonio Maceo. Final: 165 names, 0 problems.
Near matches reviewed and kept (different people): Rebecca Lee Crumpler vs hunter "Rebecca Lee"; Artemisia
Gentileschi vs "Artemis"; Tecumseh vs "William Tecumseh Sherman".

Validator (`val_names` copy): files 2 (TEXT x1, UnitInfo x1), text keys 165, ERRORS: 0 WARNINGS: 0.

## Validator gap
For zDepend files the validator only checks that the Type exists and that tag paths are live; it cannot see that a
module re-declaration merges rather than replaces (that is the DLL question answered above), and it does not check that
UniqueName values are unique game-wide. Not a problem here.

## Uncertain
- Dates marked c. / fl. are conventional; Hem Chandra Bose (1867-1949) and Delia Akeley's birth year are the least sure.
- The Statesman / General split for figures like Tecumseh and Khama III is a judgement call.
- Untested in game (as always): order is core names first, module names appended, so they appear at random like the rest.

---

# PJ part 3 - 40 loading-screen hints: evidence

Files: `HZ\staging\PJ\Modules\Horizons\Horizons_PJ_CIV4Hints.xml` (40 HintInfo, keys TXT_KEY_HZ_PJ_HINT_1..40);
text in `scratchpad\pj\text_hints.xml` (complete GameText file, for the lead to merge). Generator: `scratchpad\pj\hints_src.py`.
All XML evidence read comment-stripped (lxml remove_comments) via `scratchpad\pj\q.py`; module files override core where both exist.
`DLL` = `HZ\engine\c2c\Sources`. `PROP` = `Assets\XML\GameInfo\CIV4PropertyInfos.xml`. `SB` = `Assets\XML\Buildings\SpecialBuildings_CIV4BuildingInfos.xml`.
`OUT` = `Assets\XML\GameInfo\CIV4OutcomeInfos.xml`. Table of all crime/disease/pollution/tourism buildings: `scratchpad\pj\propb.py`.

Properties
1. PROP: DISEASE, AIR_POLLUTION, WATER_POLLUTION each have PROPERTYSOURCE_ATTRIBUTE_CONSTANT ATTRIBUTE_POPULATION iAmountPerTurn 1 on GAMEOBJECT_CITY; DLL CvPropertySource.cpp:420-428 = attribute x amount.
2. DLL CvCity.cpp:1518-1552 checkPropertyBuildings: added when value in [iMin,iMax] and canConstruct, removed when out of range or !canConstruct (obsolete tech / ReplacementBuildings active, CvCity.cpp:2951-2966); no other way to remove.
3. SB BUILDING_TOURISM_LEVEL_1..10: CommerceChanges gold 10/20, culture 10/20, iHappiness 1-4; PropertySource CRIME, DISEASE, AIR_POLLUTION, WATER_POLLUTION +2..+6 on every level.
4. SB tourism levels PrereqTech: 1 SEDENTARY_LIFESTYLE, 2 CLASSICAL_LIFESTYLE, 3 MEDIEVAL_LIFESTYLE, 4 RENAISSANCE, 5 INDUSTRIAL, 6 ATOMIC, 7 INFORMATION, 8 NANOTECH, 9 TRANSHUMAN, 10 GALACTIC_LIFESTYLE (all enabled per hz_refs). DLL: property buildings need canConstruct.
5. SB all 24 air/water pollution buildings have PROPERTY_TOURISM negative; 20 of 24 add PROPERTY_DISEASE (not the 3 Global Warming, not Reef Bleaching); about 38 of 76 crimes lower TOURISM.
6. SB POLLUTION_*_COASTAL_POLLUTION (bWater) PlotYieldChanges PLOT_OCEAN food/commerce -1/-2/-3; RED_TIDE -5/-2/-5; *_RIVER_POLLUTION (bRiver) RiverPlotYieldChanges -1..-3 food and commerce.
7. 26 buildings carry PropertySpawnUnit + PropertySpawnProperty PROPERTY_CRIME (e.g. CRIME_GANGS -> UNIT_THUG, THIEVES_HIDEOUT_UNSANCTIONED -> UNIT_THIEF). DLL CvCity::doPropertyUnitSpawn: chance = crime/2 per 10000 per spawner, owner BARBARIAN because PROPERTY_CRIME iAIWeight -150 < 0, stops when criminals on plot >= pop/2, spawned unit gets addProductionExperience; most crimes have UnitCombatFreeExperiences UNITCOMBAT_CRIMINAL (UNIT_THIEF/THUG Combat=UNITCOMBAT_CRIMINAL).
8. SB CRIME_VIGILANTISM (min 500, Code of Laws) and CRIME_ARMED_COMMUNITIES (min 650, Matchlock): PROPERTY_CRIME -30/turn, iHappiness -2 each.
9. SB POLLUTION_ACID_RAIN ReplacementBuildings DEACIDIFICATION_STATION; *_OZONE_DEPLETION -> OZONE_GENERATOR; *_GLOBAL_WARMING -> CLIMATE_GEOENGINEERING (all three regular buildings, live; DLL CvCity.cpp:2951-2966 cannot construct replaced building -> removed by checkPropertyBuildings).
10. SB DISEASE_ANTHRAX and DISEASE_SMALLPOX PrereqTech ANIMAL_HUSBANDRY, DISEASE_BIRD_FLU POULTRY_DOMESTICATION. PROP DISEASE bOAType 1; DLL CvCity.cpp:1531 skips OA-type property buildings under GAMEOPTION_COMBAT_OUTBREAKS_AND_AFFLICTIONS ("Combat - Outbreaks and Afflictions").
11. SB disease ObsoleteTech: SMART_DRUGS (Nanotech) on 9 of 16 (Anthrax, Bird Flu, Cholera, Common Cold, Dysentery, Measles, Scarlet Fever, Swine Flu, Typhoid); SMALLPOX ANTIBIOTICS (Industrial); DIPHTHERIA, SCURVY MODERN_HEALTH_CARE.
12. SB BUILDING_EDUCATION_* positive levels: YieldModifiers production/commerce +5..+65, research, iGreatPeopleRateModifier +1..+176, iPopulationgrowthratepercentage +10..+130; negative levels the mirror (-10..-130). DLL CvCity::growthThreshold (6093) applies it with getModifiedIntValue -> positive = more food needed; CvGameTextMgr.cpp:22816 labels positive values TXT_KEY_BUILDINGHELP_CITY_SLOW_GROWTH_SPEED.
13. SB EDUCATION_ARGUMENTATIVE_AWARENESS_1..13 (PrereqInCity PALACE) iAnarchyModifier +5..+65; BLISSFUL_IGNORANCE_* -5..; DLL CvPlayer.cpp:7508 player-wide, used for revolution (civic) and conversion (religion) timers and anarchy length (8662, 8757, 9076, 9114).

Hunting and animals
14. OUT OUTCOME_SUBDUE ExtraChancePromotions HUNTER1-3 +10/+15/+15, MASTER_HUNTER +20, COMBAT1-6 -2..-4; OUTCOME_HUNTING_KILL the reverse. DLL CvOutcomeList::execute weighted roll.
15. DLL CvOutcome.cpp:1087-1114 yields go to GC.getMap().findCity(owner, same area first) = nearest own city. Animal KillOutcomes carry Yields food/production (e.g. UNIT_BABIRUSA 2/1).
16. 170 of 171 land OUTCOME_SUBDUE entries have bUnitToCity = Has GOM_TECH TECH_SEDENTARY_LIFESTYLE; DLL CvOutcome.cpp:1031-1056 spawns beside the unit otherwise, 1168 in the city; GAMEOPTION_ANIMAL_TELEPORT_AWARDS ("Animal - Teleport Hunting Awards") forces delivery.
17. OUT OUTCOME_BONUS_SPAWNED PrereqTech CANINE_DOMESTICATION; 32 animals, iChance 2 (vs 90-100 kill), bonuses incl. POULTRY, PIG, FISH, DEER...; DLL CvOutcome.cpp:490-533 (tile without bonus, valid terrain/feature, no same bonus adjacent, TechReveal known), 1250 setBonusType on the unit's plot.
18. OUT TALES_SEA / SUBDUE_SEA_SMALL (PrereqTech COMMERCIAL_WHALING) / SUBDUE_SEA_LARGE (MARINE_BIOLOGY), both replace TALES_SEA, all bToCoastalCity 1; 23 sea animals = 16 large + 7 small.
19. 82 subdued units have MISSION_ANIMAL_COMBAT; OUT ANIMAL_COMBAT1 (no building) .. 5, prereq ARENA, COLOSSEUM, MINOR/MAJOR_LEAGUE_STADIUM, bCity; UNIT_SUBDUED_WOLF outcomes: gold adapt 1..5, culture adapt 5, iHappinessTimer 5; mission bKill default true (CvOutcomeMission.cpp:26).
20. UNIT_SUBDUED_COW ("Subdued Aurochs"), UNIT_SUBDUED_HORSE: MISSION_BUILD_DOMESTICATED_HERD -> OUTCOME_BUILD_DOMESTICATED_HERD (Trade, iChance 50, Python canBuildCowBonus: flat, no city, no bonus, grass/plains) and _WITH_PASTURE (Iron Working, iChance 100, sets IMPROVEMENT_PASTURE); both bNeutral 0 / bHostile 0 (barbarian default 0, CvInfos.cpp:25976) = own borders only. Python `EntryPoints\CvOutcomeInterface.py:461-540`.

Cultures
21. Modules\Cultures\Cultures_CIV4BuildingInfos.xml: 400 buildings with SPECIALBUILDING_C2C_CULTURE, all iMaxGlobalInstances 1, bNoLimit 1, iConquestProb 100. DLL CvCity.cpp:2707-2733 bNoLimit skips the wonder-count check.
22. BUILDING_CULTURE_AINU RawVicinityBonus BONUS_BEAVERS (no terrain gate); DLL CvCity::hasRawVicinityBonus (20899) = owned plot with the bonus in the city radius, no improvement/connection test (unlike hasVicinityBonus 20819).
23. ExtraFreeBonuses BONUS_ABORIGINE; UNIT_BOOMERANG_THROWER BonusType BONUS_ABORIGINE (Cultures_Cultural_CIV4UnitInfos.xml); UNIT_MUNGO_MAN BonusType BONUS_ABORIGINE, iMaxGlobalInstances 1 (Cultures_Heroes).
24. CIV4CultureLevelInfo.xml iMaxNationalWonders NONE 2 .. MONUMENTAL 31, OCC column double; DLL CvCity.cpp:2180 (OCC switch), 2183 isNationalWondersMaxed off under GAMEOPTION_NO_WONDER_LIMIT ("Disable - Wonder Limits").

Great people and specialists
25. CIV4SpecialistInfos.xml UnitCombatExperienceTypes: DOCTOR -> UNITCOMBAT_HEALTH_CARE, INVESTIGATOR -> LAW_ENFORCEMENT, CELEBRITY -> ENTERTAINER; DLL CvCity.cpp:5291-5295 changeUnitCombatFreeExperience per specialist.
26. SPECIALIST_DOCTOR research +1, iHealthPercent 100, DISEASE -2, GreatPeopleUnitType UNIT_DOCTOR ("Great Doctor"); SPECIALIST_LAWYER commerce yield +2, CRIME -1, GreatPeopleUnitType UNIT_GREAT_STATESMAN.
27. UNIT_DOCTOR Buildings includes BUILDING_UNIVERSAL_HEALTH_CARE (no iCost): iGlobalHealth 2, iGlobalPopulationChange 1; DLL CvCity.cpp:14455-14486 gives every city one growthThreshold of food once.
28. UNIT_GREAT_HUNTER GreatPeoples SPECIALIST_GREAT_HUNTER: food +5, UNITCOMBAT_EXPLORER +2 XP.
29. MISSION_REMOVE_WV_SLAVERY/CANNIBALISM/HUMAN_SACRIFICE on 12 of 13 great-person units (not Great Bombard) plus a few others; Python CvOutcomeInterface.py:11-170 removes the world view in every city; slavery removal turns settled slaves into UNIT_FREED_SLAVE / STORY_TELLER / EARLY_MERCHANT_C2C ("Supply Merchant") / HEALER.

Trade and resources
30. MISSION_HURRY_PRODUCTION_CARAVAN on UNIT_EARLY_MERCHANT_C2C (Supply Merchant), TRADE_CARAVAN (Supply Caravan), SUPPLY_TRAIN (Supply Train), FREIGHT (Supply Freight); OUT OUTCOME_HURRY_PRODUCTION_CARAVAN bCity; production goes to the city (CvOutcome.cpp:1103); unit consumed (bKill default).
31. iBaseFoodChange on EARLY_FOOD_MERCHANT (Food Merchant), FOOD_CARAVAN, FOOD_SUPPLY_TRAIN (Food Train), FOOD_FREIGHT; DLL CvUnit.cpp:27754-27805 (own city, food capped at growthThreshold - stored food, unit killed).

City management
32. DLL CvCity.cpp:2799-2812: required pop = max(iPrereqPopulation, 1 + employed + building's employed).
33. BUILDING_METROPOLITAN_ADMINISTRATION PrereqTech SOCIAL_CONTRACT, PrereqCultureLevel INFLUENTIAL, iWorkableRadius 3; DLL CvCity.cpp:19524-19559 + 4970; GAMEOPTION_EXP_LARGER_CITIES ("Expansion - Larger Cities without Metropolitan Administration") uses the culture level's iCityRadius (3 from Influential).

War
34. UNIT_CAPTIVE_MILITARY actions: FREE (bCity), SELL (Trade, bCity, owned), UPGRADE_TO_ARCHER (Archery + FLETCHERS_HUT), AXEMAN/SPEARMAN (Axe Making/Spear Making + BARRACKS, or Garrison/Military Base), each with an iCost in gold (CvOutcomeMission.cpp:81-83 checks player gold).
35. UNIT_CAPTIVE_NEANDERTHAL: UPGRADE_TO_NEANDERTHAL_GATHERER/WARRIOR ("Neanderthal Spiked Clubman")/TRACKER, iCost 15, outcomes bCity 0, bNeutral 0, bHostile 0 = own (or vassal) territory.
36. DLL CvPlayer::hasFixedBorders (30245) needs GAMEOPTION_CULTURE_FIXED_BORDERS + a civic with bFixedBorders: DESPOTISM, MONARCHY, CLOSED_BORDERS, SECURED_BORDERS, SKILLED_WORKERS, VIRTUAL_CITIZENSHIP; CvUnit::canClaimTerritory (27538): pillage-capable, not hidden nationality, isPotentialCityWork, not next to the owner's city, unowned or war action.
37. DLL CvUnit.cpp:13208-13214 defender modifier reduced by surroundedDefenseModifier (27634: GAMEOPTION_COMBAT_SURROUND_DESTROY, sums per adjacent direction with a unit of the attacker's team able to attack).

Espionage
38. CIV4EspionageMissionInfo.xml DISABLE_POWER, SABATOGE_RESEARCH, WAR_WEARINESS, BRIBE_CITY (iBuyCityCostFactor) all PrereqGameOption GAMEOPTION_ADVANCED_ESPIONAGE ("Advanced - Espionage").
39. SPECIALIST_INVESTIGATOR espionage +1, CRIME -4 per turn, GreatPeopleUnitType UNIT_GREAT_DETECTIVE.
40. UNIT_GREAT_DETECTIVE Buildings BUILDING_SCOTLAND_YARD (no iCost; Criminology, pop 7): CRIME -33/turn, espionage CommerceModifier +100, UnitCombatFreeExperiences SPY +3, LAW_ENFORCEMENT +3.

Rejected while researching (wrong or unverifiable): Crime concept "3 crime per citizen" (no such source in PROP); Great Doctor concept "Doctors give food" (XML: research + health); culture hurry "twice as dear" (iHurryCostModifier 200 = 100+200 vs ordinary base, comparison unclear); Local/Adopted culture mechanics (circular prerequisites, not understood well enough).

Near-duplicate check (`dupcheck.py`, Jaccard on content words vs all 437 existing hints incl. round 1): max 0.22 (hint 30 vs HZ_PACK_HINT_6, different units), mean 0.11; max within batch 0.39 (30 vs 31, deliberately parallel production/food pair).

Lead edit after merge: hint 20 reworded for clarity ("from Trade on it works half the time, and from Iron Working on it
always works and comes with a Pasture"); `scratchpad\pj\hints_src.py` still has the old wording.
