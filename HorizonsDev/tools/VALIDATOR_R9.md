# Round 9 validator - the rules

Written by `python validate_r9.py --rules-md` from the rule table in `validate_r9.py` (do not edit by hand; the notes below the table come from `VALIDATOR_R9_notes.md`). The live validator (`tools\hz_validate.py`) with round 7's and round 8's additions (`tools\validate_r8.py`) runs first, unchanged except for the filter named in R9-BASE and the notes; then the rules below. Every message carries its rule id.

| id | level | rule | guide section |
|---|---|---|---|
| R9-BASE | INFO | judged against the INSTALLED game with the Horizons module (rounds 1-8; hz_refs_r9_installed.json) plus every staged batch; a round-9 Type that is live is "Type already exists in the mod" | brief B1 |
| R9-F1 | ERROR | files Horizons_<B>_CIV4<Kind>.xml of the folder's own batch: module files under Modules\Horizons\, texts under XML\GameText\Modules\Horizons\ | 7 |
| R9-F2 | ERROR | only buildings (all batches), trade goods (BI), resources / improvements / builds / their art defines (BR); no technologies, events, units, promotions, civics, Python | DECISIONS 1, 6.3, 6.8 |
| R9-F3 | ERROR | no merge entries (zDepend_) except BR's worker builds: UnitInfo of the three space workers with only Type, Builds (and FormationType restated, as batch OT) | DECISIONS 1, 6.8 |
| R9-F4 | ERROR | no batch refers to another round-9 batch's new Types | 3 |
| R9-F5 | WARN | _work\gen_<b>.py, _work\verify_<b>.py and notes_<B>.md exist | 7 |
| R9-M1 | ERROR | MapCategoryTypes exactly CISLUNAR + SOLAR_SYSTEM; one of them alone only in BZ, BR and wonders with a terrain / feature gate | 2, 6.7, 6.9 |
| R9-M2 | ERROR | never EARTH, LUNAR, MARTIAN, VENUSIAN, TITANIC, JOVIAN or any other category | 2 |
| R9-M3 | WARN | terrain / feature gates (PrereqOrTerrain, PrereqAndTerrain, PrereqOrFeature) outside BZ, BR and wonders | 2, 6.7 |
| R9-K1 | ERROR | PrereqTech is a live late technology (Nanotech, Transhuman, Stellar: SLOTS_R9 / TECH_DEPTH_R9) | 2, 4 |
| R9-C1 | ERROR | iCost = cost table at the technology's cost_col (rule_REG / rule_NW / rule_WW of cost_levels_r8.tsv; cost_col from SLOTS_R9 / TECH_DEPTH_R9), never the live column | 5 |
| R9-C2 | WARN | a World Wonder above rule_WW must be a megastructure: at most 1.5 x rule_WW and ending in 55 (ERROR if not; that it is a megastructure is by review) | 5 |
| R9-S1 | ERROR | <iHurryCostModifier>10000 | 5 |
| R9-S2 | ERROR | ordinary building: cost ratings size / count / materials / complexity 1, <iConquestProb>66 | 5 |
| R9-S3 | ERROR | National Wonder: <iMaxPlayerInstances>1, <bNeverCapture>1, count and materials ratings 0 | 5 |
| R9-S4 | ERROR | World Wonder: <iMaxGlobalInstances>1, <iConquestProb>100, <iAsset>20, <MovieDefineTag> | 5 |
| R9-S5 | ERROR | <Strategy>, <Flavors>, <Advisor> present | 5 |
| R9-S6 | ERROR | no <iPrereqPopulation>: a big-city requirement is the one-time ConstructCondition Greater ATTRIBUTE_POPULATION | 5 |
| R9-S7 | ERROR | class per batch: slot batches ordinary or National Wonder, BX / BY / BQ World Wonders only, BR ordinary | 3, 4, 6.9 |
| R9-E1 | ERROR | flat commerce (CommerceChanges + YieldChanges commerce + TechCommerceChanges, positive parts) up to 40 / 60 / 90 by era; NW x2, WW x4 | 5 |
| R9-E2 | ERROR | flat production (YieldChanges production + TechYieldChanges production) up to 10 / 15 / 25; NW x2, WW x4 | 5 |
| R9-E3 | ERROR | happiness + health together (iHappiness, iHealth, area, global, bonus and tech changes; positive parts) up to 4 / 5 / 5; NW x2, WW x4 | 5 |
| R9-E4 | ERROR | specialist slots (SpecialistCounts) up to 2; NW x2, WW x4 | 5 |
| R9-E5 | WARN | property sources about 10 to 35 a turn (WARN above 35; NW x2, WW x4) - as live buildings of the era is by review | 5 |
| R9-E6 | ERROR | percent modifiers: ordinary at most ONE of at most 3 (BG charter and last step 5; BI BonusProductionModifiers 5); NW at most 8; WW at most 15 in its city, 3 across the empire; no empire-wide modifier on an ordinary building | 5, 6.3, 6.4, 6.6 |
| R9-E16 | WARN | percent modifiers that multiply no output (anarchy, war weariness, hurry anger, nuke, air, unit upgrade price, occupation, capture resistance): WARN above 3 / 8 / 15 - by review whether they count as "the like" of section 5 | 5 |
| R9-E7 | ERROR | iMaintenanceModifier no lower than -5 / -10 / -15 (ordinary / NW / WW) | 5 |
| R9-E8 | ERROR | food: none (flat, percent, per citizen, plot yields, food kept, growth rate) except BH (flat, at most 15 a building, 120 the batch), the Granary charter line (120 the line), BR buildings (10 each) | 5, 6.6, 6.8 |
| R9-E9 | ERROR | per-citizen effects (YieldPerPopChanges, CommercePerPopChanges, iHappinessPercentPerPopulation, iHealthPercentPerPopulation): none, except BG (charter one of at most 25, last step one of at most 25, Granary charter none), BH (two buildings happiness 2, two health 2), each wonder batch two World Wonders with one per-citizen commerce of at most 50 | 5, 6.6, 6.9 |
| R9-E10 | ERROR | forbidden: free technologies, free units (PropertySpawnUnit), golden ages, population gifts (iPopulationChange, iGlobalPopulationChange), work radius, VictoryThresholds / VictoryPrereq, any destiny station or Great-Filters building named | 5 |
| R9-E11 | ERROR | trade routes: at most +1; only in BE (at most 8 buildings), the Free Port charter line (one building) and World Wonders; no iCoastalTradeRoutes / iGlobalTradeRoutes outside World Wonders | 5, 6.4, 6.6 |
| R9-E12 | WARN | free specialists (FreeSpecialistCounts, iFreeSpecialist, area / global) work without a citizen: a population gift in effect - by review | 5 |
| R9-E13 | WARN | yields on plots, bonuses or specialists (TerrainYieldChanges, PlotYieldChanges, BonusYieldChanges, SpecialistYieldChanges ...): scale with the city, not covered by the flat caps - by review | 5 |
| R9-E14 | ERROR | no religious buildings (ReligionType, PrereqReligion, StateReligion, HolyCity, GlobalReligionCommerce, ReligionChanges ...) | 6.5 |
| R9-P1 | ERROR | flammability only in the one-time form (Properties / iPropertyValue, as live buildings give it), never as a per-turn source (a PropertyManipulators PropertySource on PROPERTY_FLAMMABILITY: flammability has no decay, a per-turn source reaches every fire threshold within turns); crime, disease, education, tourism and pollution keep their per-turn sources | DECISIONS 22 |
| R9-GB1 | ERROR | GlobalBuildingExtraCommerces on a National or World Wonder: at most 5 commerce per copy of the partner building, at most four such wonders per batch (inside these limits no warning) | DECISIONS 12 |
| R9-GB2 | WARN | GlobalBuildingExtraCommerces: the partner building is one of the wonder's own batch | DECISIONS 12 |
| R9-K2 | WARN | iMilitaryProductionModifier reaches only units with the military-production flag - of the space units four infantry kinds, no warship: a building that promises faster ships uses UnitCombatProdModifiers for the ship unit combats (BX's Fusion Drive Proving Ground, BY's Medusa); keep it only if the building means infantry | DECISIONS 21 |
| R9-E15 | REVIEW | the deciding test:the round as a whole adds at most half of what the live late buildings of an orbital city add in research, gold and production, about as much in culture, happiness and health, at most 15 citizens to the food ceiling (slots_check_r9.py section 5 prints both sums, as live_sums_r9.py, and the ratios) | 5 |
| R9-L1 | ERROR | slot plan: one building per slot of the batch; a deviation is a slot move - legal (WARN) if the same era and within three cost columns, at most six per batch; any other deviation, an empty slot, or a building on a technology without a slot is an ERROR | 4 |
| R9-L2 | REVIEW | the subject honestly follows from the technology and the batch's theme; nothing repeats orbital_now; every slot move is listed in notes_<B>.md with its reason | 4 |
| R9-L3 | ERROR | National Wonders: 5 per slot batch, at least one per era; BG none | 4, 6.6 |
| R9-BS1 | ERROR | BS / BL: great-people points at most 3 a building; at most six buildings per batch with a great-people rate (points or modifier) | 6.1 |
| R9-BS2 | REVIEW | BS / BL: a third of the batch does something besides research | 6.1 |
| R9-BM1 | ERROR | BM: free experience (UnitCombatFreeExperiences, DomainFreeExperiences, iExperience, iGlobalExperience) at most 3 a building, at most eight such buildings; free experience outside BM, BG's Bastion line and wonders: WARN | 6.2 |
| R9-BM2 | WARN | BM: the Preparedness property on at most six buildings and only if batch YP's notes say it acts in space cities (by review) | 6.2 |
| R9-BI1 | ERROR | BI: at most eight new trade goods BONUS_HZ_<NAME>, manufactured (no map placement, OP's shape) | 6.3 |
| R9-BI2 | ERROR | BI: each new good made (ExtraFreeBonuses) by one or two buildings of the batch | 6.3 |
| R9-BI3 | ERROR | BI: each new good used by at least two other buildings of the batch (PrereqBonuses / Bonus, BonusHappinessChanges, BonusHealthChanges, BonusProductionModifiers of at most 5) | 6.3 |
| R9-BI4 | ERROR | BI: at least ten buildings make a LIVE resource | 6.3 |
| R9-BE1 | WARN | BE: a trade-route building says in its Strategy text that routes pay only in a city joined by trajectory routes | 6.4 |
| R9-BC1 | ERROR | BC: great-people points at most 3 a building (National Wonder 6), at most ten buildings with great-people points | 6.5 |
| R9-G1 | ERROR | BG: the eight charter Types exist, ordinary, both orbital categories, on Nanotech technologies (WARN beyond middle Nanotech, cost_col over 104) | 6.6 |
| R9-G2 | ERROR | BG: no <PrereqNotInCityBuildings> anywhere in the batch - charters are not exclusive | 6.6 (DECISIONS 10) |
| R9-G3 | ERROR | BG: a charter needs BUILDING_HZ_BERNAL_SPHERE in the city and the one-time gate of more than 30 citizens | 6.6 |
| R9-G4 | ERROR | BG: four steps per charter, each needing the charter and the step before it; one-time gates of more than 40, 90, 160, 240; step 1 Nanotech, step 2 Transhuman, step 4 Stellar | 6.6 |
| R9-G5 | WARN | BG: the eight charters carry comparable Flavors weight (largest sum at most 1.5 x smallest) | 6.6 |
| R9-G6 | REVIEW | BG: comparable worth; each charter's per-citizen effect is of its own output; texts tell a civic act (who asked, what part of the habitat's life it set apart) | 6.6 |
| R9-Z1 | ERROR | BZ: every building belongs to one line: near-Earth (CISLUNAR alone), sunward (SOLAR_SYSTEM + PrereqOrTerrain TERRAIN_INNER_SOLAR_SYSTEM), belt and giants (TERRAIN_OUTER_SOLAR_SYSTEM), far dark (TERRAIN_TRANSNEPTUNIAN_SPACE); a feature gate (ASTEROIDS, PLANETARY_RING, OORT_CLOUD, SEDNOID, SMALL_MOON) may replace the terrain gate on at most eight buildings | 6.7 |
| R9-Z2 | WARN | BZ: line sizes 10 / 8 / 8 / 6; a feature-gated building counts with the line of its place (ASTEROIDS, PLANETARY_RING, SMALL_MOON: belt and giants; OORT_CLOUD, SEDNOID: far dark) | 6.7 |
| R9-R1 | ERROR | BR resources: Type BONUS_HZ_<NAME>, Description / Civilopedia / ArtDefineTag by the naming rule, TechReveal and TechCityTrade a late technology | 6.8 |
| R9-R2 | ERROR | BR resources: a terrain rule on space terrains only (ORBIT, CISLUNAR_SPACE, INNER / OUTER_SOLAR_SYSTEM, TRANSNEPTUNIAN_SPACE), a live class, iPlacementOrder 0..15, iConstAppearance above 0, no bNormalize, no MAPCATEGORY_EARTH | 6.8; ENGINE_FACTS_R7_BONUS T1-T7 |
| R9-R3 | ERROR | BR resources: plot food change at most 1; health / happiness at most 1 (T11) | 6.8 |
| R9-R4 | ERROR | BR resources: a bonus art define in the batch's *_CIV4ArtDefines_Bonus.xml (a missing one crashes the game at start); FontButtonIndex an own glyph of font row 13 (-100 ... -76) or a shared live glyph (0 ... 249) | 6.8; ENGINE_FACTS_R7_BONUS T4; DECISIONS 11 Q-A |
| R9-R5 | ERROR | BR buildings: each needs one of the batch's resources in the vicinity; one building per resource | 6.8 |
| R9-R6 | ERROR | BR improvements IMPROVEMENT_HZ_ / builds BUILD_HZ_: every build makes a new improvement, every new improvement has a build, and the space workers get every build | 6.8, ROUND3_GUIDE (batch OT) |
| R9-R8 | ERROR | BR improvements: food 0 to 2 (on the plain plot and on each resource) | 6.8; DECISIONS 11 Q-F |
| R9-R7 | REVIEW | the yield parity rule (never below the best live improvement of the terrain, at most 25 percent above); BR: an improvement does not beat the habitat chain for the AI's workers unless meant; prospectors_BR.md specifies the placement in a running game | 6.8; DECISIONS 11 Q-B, Q-D |
| R9-W1 | ERROR | BX / BY / BQ: every building is a World Wonder of the batch's era | 6.9 |
| R9-W2 | ERROR | one wonder per technology at most (within the batch; across staged wonder batches WARN) | 6.9 |
| R9-W3 | WARN | wonder count 16 / 18 / 21 (one or two over is fine) | 6.9 |
| R9-W4 | WARN | prefer technologies whose orb_wonders (TECH_DEPTH_R9) is 0 | 6.9 |
| R9-W5 | REVIEW | two thirds things a habitat builds, one third institutions; real proposals first | 6.9 |
| R9-W6 | WARN | a wonder's terrain / feature gate is one of 6.7's (INNER / OUTER_SOLAR_SYSTEM, TRANSNEPTUNIAN_SPACE; ASTEROIDS, PLANETARY_RING, OORT_CLOUD, SEDNOID, SMALL_MOON); others (planet terrains) are checked for reach by review | 6.9, 6.7 |
| R9-T1 | ERROR | texts present: name, pedia and Strategy for every building; name and pedia for every resource, improvement and build | 5 |
| R9-T2 | ERROR | ASCII-only texts: no percent sign, no <, >, &, no long dashes, curly quotes or ellipsis characters (accented letters as numeric entities are fine) | 5; AGENT_RULES 11 |
| R9-T3 | WARN | pedia 60 to 160 words (90-160 for a real proposal, 60-110 extrapolated) | 5 |
| R9-T4 | WARN | Strategy one or two sentences | 5 |
| R9-T5 | REVIEW | true history with sources in notes; sober hard science fiction; no living organisation, company or private person as a name | 5; AGENT_RULES 9-10 |
| R9-A1 | ERROR | art_<B>.tsv exists with header id kind subject brief | 7; ROUND8_GUIDE 14 |
| R9-A2 | ERROR | an icon row for every building and new resource, a splash row for every World Wonder, glyph and model rows for every BR resource | 5, 7, 6.8 |
| R9-A3 | WARN | art rows: id hz_<name>, a known kind, no row nothing points at | ROUND8_GUIDE 14 |
| R9-N1 | ERROR | a display name differs from every name of the pack (rounds 1-8), of the fixed charters and of the other round-9 batches (the mod's own names: the live validator's "English name ... already used") | DECISIONS 4 |

## How to run

    python HZ\tools\validate_r9.py HZ\staging\<B> [HZ\staging\<B2> ...]     about 30 s
    python HZ\tools\validate_r9.py --rules | --rules-md                     this table
    python HZ\tools\names_r9.py "Name" | TYPE | TYPE="Name" | --batch <B> [--mine <B>]
    python HZ\tools\slots_check_r9.py                                       the whole round
    python HZ\tools\selftest_r9.py                                          the proof (fixtures\)
    python HZ\tools\build_refs_r9.py        rebuild the judging base after the game changes

The last line is `ERRORS: n  WARNINGS: m`; exit code 1 on any ERROR. ERROR = must be fixed; WARN = fix or accept
consciously (say so in notes_<B>.md); REVIEW = no mechanical check, the reviewer judges; INFO = how the tool works.
A line `R9-.. TOOL FAULT` means the tool is wrong: say so in your notes and go on.


## Judging base (brief B1): the installed game WITH the Horizons module

Round 8 judged against the game WITHOUT the Horizons module (`HZ_EXCLUDE=Horizons`, `tools\hz_refs.json`) plus every
staged batch, because round 8's batches were themselves about to be installed. For round 9 that base is wrong:
`python prove_base_r9.py` (2026-11-15, after round 8's install) shows

| | round 8's base B (hz_refs.json of 2026-11-14 + staging + plans) | round 9's base A (`hz_refs_r9_installed.json`) |
|---|---|---|
| Types of the installed Horizons module known | 7262 - 1955 (every art define the art build generated: 1346 building, 592 movie, 17 bonus) | 7262 of 7262 |
| live non-pack buildings with the installed PrereqTech | 137 differ (re-homes of rounds 7 and 8, e.g. BUILDING_ADVERTISING_AGENCY TECH_PROPAGANDA -> TECH_HZ_ADVERTISING) | all |
| technologies | 944 + 316 plan rows; 0 differ in era / enabled | 1260 as installed |
| SLOTS_R9 / TECH_DEPTH_R9 cost_col against the frozen cost column | - | 0 differ |

So `validate_r9.py` sets `HZ_EXCLUDE=''` and loads `hz_refs_r9_installed.json` (written by `build_refs_r9.py`:
`tools\build_refs.py` run read-only with its output redirected, and round 8's 175 technologies added to the frozen
cost columns from `TECH_PLAN_R8.tsv`, as validate_r8 did). Consequences: a reference to any live Type of rounds 1-8
resolves; a round-9 Type that already exists anywhere in the installed game is "Type already exists in the mod (a
same-named entry would silently patch it)" - a round-9 entry is never read as a merge of a live one; a text key of
the pack is "already exists". The staged batches of rounds 1-8 are still read for cross-batch references (harmless
duplicates). When the installed game changes, run `python build_refs_r9.py` again (the validator prints a note when
the Horizons module is newer than the cache).

## The live validator on round-9 files: what is dropped or changed (Report9._keep)

* BR's resources are map resources: the manufactured-bonus messages "map-placement tag; manufactured bonuses must not
  have any" and "TechReveal and TechCityTrade differ" are dropped for BR (R9-R1 ... R9-R4 judge them).
* "art file not found" for a path under an `.../Horizons/...` art folder becomes a WARN: art is painted after round 8
  closes (DECISIONS 9); R9-A2 checks that it is requested in `art_<B>.tsv`.
* "English name ... also used by X in staging" is dropped when both entries name ONE text key (an improvement and its
  build), as round 8 did.
* `ART_DEF_MOVIE_HZ_<NAME>_<B>` is accepted when the plain define is already taken (round 8's art build rule).

## For the coordinator (readings the guide leaves open; the validator takes the reading closest to its words)

1. **Commerce cap (R9-E1)** counts `CommerceChanges` AND the commerce of `YieldChanges` and `TechCommerceChanges`
   (the guide names `CommerceChanges` only; flat yield commerce is flat commerce too).
2. **Percent modifiers (R9-E6)**: the "at most one" applies to every ordinary building, BG's lines included (6.6: "everything else
   obeys section 5"); National / World Wonders get value caps only (8; 15 local / 3 empire-wide), no count. An
   empire-wide modifier on an ordinary building is an ERROR (it stacks once per city); on a National Wonder the World
   Wonder's 3 applies. Modifiers that multiply no output (anarchy, war weariness, hurry anger, nuke, air, upgrade
   price, occupation, capture resistance) are R9-E16 WARN above 3 / 8 / 15 - batch BM uses `iNukeModifier -20`.
   BI's 5-percent allowance covers `BonusProductionModifiers` and `BonusYieldModifiers` (BI uses the latter for its
   goods).
3. **Class multipliers** (NW x2, WW x4) are applied to every row of the cap table, specialists and property sources
   included.
4. **Food (R9-E8)**: every form counts (flat, percent, per citizen, plot / terrain / bonus yields, `iFoodKept`, a faster
   growth rate). The BH / Granary / BR allowances count FLAT food; `iFoodKept` there is a WARN.
5. **Free specialists (R9-E12)** and **empire-wide extra commerce on other buildings** (`GlobalBuildingExtraCommerces`,
   R9-E13; used today by BC, BE, BZ) are WARN "by review" - they scale with the city or the empire and the guide does
   not name them.
6. **Trade routes (R9-E11)**: `iCoastalTradeRoutes` / `iGlobalTradeRoutes` only on World Wonders (at most 1).
7. **BG (R9-G4)**: step eras read from "one more in Nanotech, one or two in Transhuman, one or two in Stellar": step 1
   Nanotech, step 2 Transhuman, step 3 Transhuman or Stellar, step 4 Stellar. A per-citizen FOOD effect is allowed
   only on the Granary line's last step (the Granary charter itself has none).
8. **Slots (R9-L1)**: an empty slot is an ERROR (DECISIONS 2: slot quotas are exact); "within three cost columns" is
   measured on `cost_col`, not the live column; the moves are found by a maximum matching, so the author need not
   say which slot moved where (but must list them in the notes, R9-L2).
9. **National Wonders (R9-L3)**: exactly 5 per slot batch is an ERROR rule (the guide: "5 per batch").
10. **BI (R9-BI4)**: "at least ten buildings make a LIVE resource" is an ERROR rule, as binding as the rest of 6.3.
11. **BZ (R9-Z2)**: a feature gate replaces the terrain gate, so a feature-gated building belongs to no named line;
    the line counts leave them out and say how many there are (WARN only).
12. **BR art ids**: round 7's convention (`hz_bonus_<name>` icon, `hz_bn_<name>` model, `hz_glyph_<name>` glyph); any
    glyph / model row whose id contains the resource's name is accepted.
13. **Strategy (R9-T4)**: counted by sentence ends; the authors' short label sentences ("A National Wonder.") count.
14. **Pedia length (R9-T3)**: one band 60-160 words (the tool cannot tell a real proposal from an extrapolation).
15. **Wonders gated on planet terrains (R9-W6, WARN)**: 6.9 allows "a terrain gate as 6.7"; BY / BQ gate on Mercury,
    the Sun, Venus, the giants, Kuiper objects and cislunar terrains. By orbmodel_r9's rules (a deep-space city with
    any SOLAR_SYSTEM body in reach) `BUILDING_HZ_VENUS_SPIN_WORKS` (BQ) can be built by NO orbital city - Venus
    terrains carry another map category; `slots_check_r9.py` section 4 lists such buildings.
16. **Charter technologies**: BG's `BUILDING_HZ_CHARTER_BASTION` sits at cost_col 106 (WARN, "early to middle
    Nanotech"); the charters on cost_col 100 need `BUILDING_HZ_BERNAL_SPHERE`, which comes with Planetary Manufacturing
    (x104) - the live validator's "requires X well after" WARN; a habitat cannot take such a charter before x104.

## Proof (brief B4)

`python selftest_r9.py` (fixtures in `fixtures\good\`, broken copies in `fixtures\broken\`, scratch staging
`fixtures\staging\`; nothing in `HZ\staging`): the seven correct batches pass with `ERRORS: 0` (BS 33 slot buildings
with one legal slot move, BG 8 charters + 32 line steps, BZ 32, BI 33 with two new goods, BH 33, BX 16 wonders, BR two
resources); every one of the 95 broken copies is caught by its rule at its level (table: `fixtures\SELFTEST_R9.txt`).

## Run over the authors' staged batches (2026-11-15 evening; the batches were not edited)

Tool faults found and fixed on the way:
* R9-BI3 did not count `BonusYieldModifiers` as a use of a trade good (BI uses it for Fabber Kits) - now it does, with
  the 5-percent cap.
* `iNukeModifier` (BM) was counted as a percent modifier with the cap 3 - modifiers that multiply no output are now
  R9-E16 (WARN, by review).
* R9-A1 reported a missing `art_BR.tsv` while BR had staged nothing - now only when a picture is needed.
* R9-L1 reported legal slot moves as ERROR - they are WARN.
* the space workers are `UNIT_SOLARSAIL_WORKER`, `UNIT_MAGSAIL_WORKER`, `UNIT_NANOWORKER` (batch OT's merge file).

Findings that are the batches' own (for their authors / reviewers): BM `FLAVOR_HAPPY` is no live flavour (4x), BM
`iNukeModifier -20` (R9-E16), BC 14 buildings with great-people points (at most ten), BC an ordinary building with
`iMaintenanceModifier -10`, BY three text keys also defined by BQ, many Strategy texts of three short sentences
(R9-T4), `GlobalBuildingExtraCommerces` in BC / BE / BX / BY / BZ (R9-E13, for the coordinator).
