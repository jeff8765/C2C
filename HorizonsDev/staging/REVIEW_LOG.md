# Horizons independent review - change log (2026-11-10)

Reviewer: lead review agent, with seven review forks (F1 HP/HA/HC, F2 HR/HI, F3 HT/HN, F4 IG, F5 UN/PD, F6 EV, F7 text of the
Earth batches plus a scan of all text). Numeric comparison script: `Seview\stats.py` (outputs `stats_full.txt`,
`stats_flags.txt`, `rare_tags.txt`). Per-fork evidence follows the reviewer's own changes.

Final validator, all batches together (`hz_validate.py HP HA HC HR HI HT HN IG UN EV PD`):
25 files, 162 buildings (WW 110, NW 2, regular 50), 108 events, 35 triggers, 745 text keys - ERRORS: 0   WARNINGS: 0.
Note: EV must ship with HI, HR and HT (six of its triggers reference wonders from those batches); validated alone it reports
six unknown-building errors.

## Reviewer changes (applied after the forks reported)

| file | Type | what was wrong | evidence | change |
|---|---|---|---|---|
| HA/Modules/Horizons/Horizons_HA_CIV4BuildingInfos.xml | BUILDING_HZ_BABYLONIAN_KITCHEN | Permanent wonder (no ObsoleteTech); `PrereqOrBuildings` Butchery / Bakery / Tavern omitted their replacements, so a city where all three are replaced (Pub x45, Meat Packing Plant x68, Food Manufacturing District x102) can no longer build it. Same defect class F2 fixed on Van Eyck's Studio. | Live `ReplacementBuildings`: BUTCHERY -> MEAT_PACKING_PLANT, MEAT_INDUSTRY_CONGLOMERATE; BAKERY -> FOOD_MANUFACTURING_DISTRICT; TAVERN -> PUB, DIVE_BAR, ...; prerequisites need an ACTIVE building (F1/F2 DLL reading). | Added PUB, MEAT_PACKING_PLANT, FOOD_MANUFACTURING_DISTRICT to the OR list. |
| HA/Modules/Horizons/Horizons_HA_CIV4BuildingInfos.xml | BUILDING_HZ_APIARY_OF_TEL_REHOV | Permanent wonder; `PrereqInCityBuildings` APIARY only. Apiary is replaced by Food Manufacturing District (x102). | Live BUILDING_APIARY `ReplacementBuildings` FOOD_MANUFACTURING_DISTRICT. | `PrereqInCityBuildings` APIARY -> `PrereqOrBuildings` APIARY, FOOD_MANUFACTURING_DISTRICT. Strategy text still accurate. |
| HC/Modules/Horizons/Horizons_HC_CIV4BuildingInfos.xml | BUILDING_HZ_DUJIANGYAN | Permanent wonder; `PrereqInCityBuildings` IRRIGATION_CANALS only; canals are replaced by River Administration (x95). | Live BUILDING_IRRIGATION_CANALS `ReplacementBuildings` RIVER_ADMINISTRATION. | -> `PrereqOrBuildings` IRRIGATION_CANALS, RIVER_ADMINISTRATION. Strategy text still accurate. |
| HP/Modules/Horizons/Horizons_HP_CIV4BuildingInfos.xml | BUILDING_HZ_LION_MAN | `PrereqInCityBuildings` STORYTELLER; Storyteller is replaced by School of Scribes at Writing (x28), which can be researched before the wonder's ObsoleteTech Sculpture (x26), locking the wonder out in that city. | Live BUILDING_STORYTELLER `ReplacementBuildings` SCHOOL_OF_SCRIBES (x28), LIBRARY (x34). | -> `PrereqOrBuildings` STORYTELLER, SCHOOL_OF_SCRIBES. Strategy text still accurate. |
| HR/XML/GameText/Modules/Horizons/Horizons_HR_CIV4GameText.xml | TXT_KEY_BUILDING_HZ_VAN_EYCKS_STUDIO_STRATEGY | Strategy named only the Portrait Painter after F2 widened the prerequisite. | F2 change below. | "it needs Dye and a Portrait Painter." -> "it needs Dye and a Portrait Painter or the photography studio that succeeds it." |

Validator after these changes: see the all-batch summary above.

# Review part F1 - batches HP, HA, HC (building XML, steps 1-4)

Entries reviewed: HP 19 (11 WW, 8 ordinary), HA 19 (16 WW, 3 ordinary), HC 26 (22 WW, 4 ordinary) = 64.
Validator after review: `hz_validate.py staging/HP staging/HA staging/HC` -> ERRORS: 0 WARNINGS: 0.

## Changes made
None. No clear defect (wrong positional order, provably wrong tag meaning, value > 2x the live envelope,
unsatisfiable gate) was found in these three batches.

## What was checked (evidence)
* Positional lists read against Strategy text for all 64: every CommerceChanges / CommerceModifiers /
  GlobalCommerceModifiers / YieldChanges / BonusYieldChanges / BonusCommercePercentChanges / TechCommerceChanges /
  GlobalBuildingExtraCommerces entry is in the slot its Strategy describes.
* Tag semantics confirmed in DLL source (S\dllsrc unless noted):
  - `Properties/Property` (Dholavira -10, several +1/+2 flammability): CvCity::processBuilding adds the value once to the
    city's property on build and subtracts it on removal (CvCity.cpp ~4685); it is also the building's own burn score
    (~10607; wonders are skipped). Static offset, not per-turn. Live Regular buildings use -100..+50, -10 x9 -> in range.
  - `bProvidesFreshWater` -> changeFreshWater (5047, 20823): irrigation + fresh-water health. 10 live users (Modern Waterworks...).
  - `BonusHealthChanges` -> +good health while the city has the bonus (5058). Kitchen text matches.
  - `BonusCommercePercentChanges` is flat commerce x100 (getBuildingCommerce100, 12394): Tyrian 200 = +2 gold with Murex.
  - `RiverPlotYieldChanges` -> added to every worked river plot of the city (11153). Dujiangyan text matches.
  - `iFoodKept` -> food-kept percent on growth (4752, 9910). `iInvestigation` -> city extra investigation (4945).
  - `iCitiesPrereq` -> player must own N cities (CvPlayer 6977). `iAreaHappiness` -> area (landmass) happiness (CvPlayer 7678).
  - `bWater`+`bRiver` = river OR coast (isValidBuildingLocation 18779); Grand Canal / Raft Landing correct.
  - PrereqOrBuildings: obsolete members skipped, list waived if all obsolete, otherwise needs an ACTIVE member (2952).
  - Free copies count as hasBuilding, so ObsoletesToBuilding converts them (CvTeam::changeObsoleteBuildingCount, master).
* Rare tags vs live: HEALS_AS_NAVAL (18 live uses), UnitCombatProdModifiers child `UnitCombatProd` (live shape), iWorkerSpeedModifier
  (live 25-50; Olduvai 15), iInvestigation (live 5-50; 5), iGlobalMaintenanceModifier (live -10/-25; -5), iRevIdxNational
  (Aachen -10; Althing -3), disease (live WW -100 Hippocratic, -50 Atlantis; Lazzaretto -40), crime (Magna Carta -20 vs
  class-wide -75/-100), flagged values all inside the live class envelope.
* Requirements: all referenced buildings live and unlocked no later than the entry (only MASTER_HUNTER_TRADITION is
  non-buildable; it is the obtained successor of Hunting Instructions, so listing it is right). Every bonus is tradeable
  (TechCityTrade) by the entry's tech. Every ObsoleteTech is after PrereqTech and enabled. Terrain gates use the live
  PrereqOrTerrain shape; TERRAIN_BARREN is a foundable Earth terrain. HP ordinary buildings follow the live
  City Planning -> ObsoletesToBuilding/ReplacementBuildings ANCIENT_CUSTOMS pattern (Tumulus, Wild Herbs Gatherer, 20+ others).

## Recommendations (not applied - judgement / low risk)
1. HA BUILDING_HZ_BABYLONIAN_KITCHEN (permanent): PrereqOrBuildings Butchery/Bakery/Tavern omits their replacements
   (Pub x45, Meat Packing Plant x68, Food Manufacturing District x102). A city where all three are replaced cannot build it.
2. HA BUILDING_HZ_APIARY_OF_TEL_REHOV (permanent): needs an active Apiary, which Food Manufacturing District replaces at x102.
3. HC BUILDING_HZ_DUJIANGYAN (permanent): needs active Irrigation Canals, replaced by River Administration at x95.
4. HP BUILDING_HZ_LION_MAN: PrereqInCityBuildings Storyteller is replaced by School of Scribes at Writing (x28), which can be
   researched before the wonder's ObsoleteTech Sculpture (x26); a PrereqOrBuildings Storyteller/School of Scribes/Library
   would close that gap.
5. HC BUILDING_HZ_TOWER_OF_THE_WINDS: the free Weather Vanes do not just "retire" at Climate Models (x83) - every city still
   holding one is given a permanent Meteorology Lab (ObsoletesToBuilding). Same as live Great Pyramid / Hippocratic Oath /
   Temple of Ptah / Hadrian's Wall, so accepted; add ObsoleteTech TECH_METEOROLOGY if that late gift is unwanted.
6. HA BUILDING_HZ_SHIPSHEDS_OF_ZEA: UNIT_GREAT_ADMIRAL appears as GreatPeopleUnitType in no core building file (author's
   own flag). Works mechanically; swap to UNIT_GREAT_GENERAL if an Ancient-era admiral is unwanted.
7. HP ordinary Spear Hardening Pit / Hafting Bench switch off once the city builds Ancient Customs (x23, ReplacementBuildings),
   which does not carry their military effect. Live pattern, so kept; drop their ReplacementBuildings if the effects should
   last to City Planning.


## F2 - batches HR (17) and HI (20)

| file | Type | what was wrong | evidence | change |
|---|---|---|---|---|
| HR/Modules/Horizons/Horizons_HR_CIV4BuildingInfos.xml | BUILDING_HZ_VAN_EYCKS_STUDIO | Required building is replaced 11 columns after the wonder unlocks, and the wonder never obsoletes: `PrereqInCityBuildings` BUILDING_PORTRAIT_PAINTER only. In any city that has built a Photography Studio (x62) or Hypermarket (x103) the Portrait Painter is replaced (inactive), so the wonder cannot be built there; late builders are locked out progressively. | Live Regular_CIV4BuildingInfos: BUILDING_PORTRAIT_PAINTER (TECH_OIL_PAINTING x51) has `ReplacementBuildings` PHOTOGRAPHY_STUDIO (TECH_PHOTOGRAPHY x62), HYPERMARKET (x103) and `ObsoletesToBuilding` PHOTOGRAPHY_STUDIO; prerequisites need an ACTIVE building (CvCity::canConstruct). Every other in-city prerequisite in HR/HI was checked and is either never replaced or replaced only after the wonder's own ObsoleteTech. | `PrereqInCityBuildings` PORTRAIT_PAINTER -> `PrereqOrBuildings` PORTRAIT_PAINTER, PHOTOGRAPHY_STUDIO, HYPERMARKET (the live replacement chain, same pattern the HC/HI/HT authors used). Validator HR+HI: ERRORS 0, WARNINGS 0. |

Optional text follow-up (not applied, GameText not mine): TXT_KEY_BUILDING_HZ_VAN_EYCKS_STUDIO_STRATEGY
"it needs Dye and a Portrait Painter." -> "it needs Dye and a Portrait Painter or the photography studio that succeeds it."

Checked and found correct (no change): every positional CommerceChanges / CommerceModifiers / GlobalCommerceModifiers /
GlobalBuildingExtraCommerces / YieldChanges / YieldModifiers / BonusYieldModifiers list in both batches matches its Strategy
text; TechCommerceChanges and BonusCommercePercentChanges are hundredths (CvCity uses getTechCommerceChanges100 /
iExtraRate100), so Uraniborg +3 research per tech and Potosi +2 gold per silver bonus are as described.


# F3 review log - batches HT (19 entries) and HN (18 entries), building XML

No edits made. No clear defect found in either building file; nothing in GameText needs changing.

## What was checked (evidence)
* Positional lists of all 37 entries read against Strategy text: every CommerceChanges / CommerceModifiers / YieldChanges /
  GlobalBuildingExtraCommerces / TechCommerceChanges value sits in the slot the Strategy describes
  (e.g. Hydrophone -2 gold / +3 espionage; Bletchley -10/+8/0/+15 and +25 espionage modifier; Kitty Hawk and Arecibo
  TechCommerceChanges 700 / 800 in the research slot = +7 / +8 research, hundredths per CvBuildingInfo getTechCommerceChanges100;
  Kalundborg yield [0,5] = production; Roslin / CRISPR yield [n] = food; Spaceport America 20 gold / 5 culture).
* Every stats flag for HT/HN investigated; all within live precedent:
  Tabulating Bureau iMaintenanceModifier -5 (flag is a sign artefact; negative maintenance modifiers are normal);
  Keroman HealUnitCombatTypes HEALS_AS_NAVAL 10 and iAirModifier -25 = Pearl Harbor / Scapa Flow exactly;
  Bletchley espionage modifier 25 = Alamut; SOSUS +3 espionage per Hydrophone (Orient Express 2);
  Bretton Woods iGlobalTradeRoutes 1 (Behistun, Petra, Sultan Qaboos = 1); TAT-8 foreign trade 50 (Orient Express 50);
  Spaceport America iSpaceProductionModifier 15 (Cosmonaut Training Centre 15; Laboratory 20, SETI 50);
  LIGO GP modifier 20; Skunk Works air XP 4 / stealth production 20; Kitty Hawk 10 + 4x7 = 38 research and Arecibo
  12 + 3x8 = 36 vs Bell Labs 18 + 10 tech rungs, DARPA 20 + 5 rungs.
* Rare-tag semantics (DLL source S\dllsrc, plus master CvUnit.cpp in S\review\dl\f3):
  GlobalYieldModifiers -> CvPlayer::processBuilding changeYieldRateModifier (all cities); only live users are 4 achievement
  pseudo-buildings in SpecialBuildings (4 food; 5 food/10 prod; 10 prod; 8 commerce), so Haber-Bosch is the first real
  building with it - mechanically sound.
  iDCMAirbombMission: CvUnit airbomb missions; 2 = target class for AirBomb2, 3 = AirBomb3 (live Radar Station 2). HT values
  (Seaplane 2, Sub Pen 3, Hydrophone 2) follow that pattern.
  iAirUnitCapacity 2 on Seaplane Base vs Airport 4, Military Airbase 5, Commercial Airport 6.
  FreePromoTypes: CvCity::assignPromotionsFromBuildingChecked -> canAcquirePromotion(Promote|ForFree); PROMOTION_SONAR
  UnitCombats = steam / diesel / nuclear ships + submarines, TechPrereq TECH_SONAR (= SOSUS tech) -> "ships built here" is right.
  UNITCOMBAT_SUBMARINE carried by 8 live subs (Submarine, U-Boat, Attack/Nuclear/Stealth/Unmanned/Fusion sub, Nautilus);
  UNITCOMBAT_STEALTH by 7 aircraft (Stealth Fighter/Bomber/Chopper, F-22, UAV, Modern Fighter, Scramjet);
  UNITCOMBAT_DREADNOUGHT is the heavy-armour class (Plasma Armor, Thermobaric Tank, Stealth/Future Armor, Dreadnought).
  HEALS_AS_NAVAL is carried by sea units via their heal-as lists (78 uses in U_Sea).
  GlobalBuildingProductionModifiers = player BuildingProductionModifier; BonusYieldModifiers = city BonusYieldRateModifier
  while the city has the bonus; UnitCombatProdModifiers = city-local.
* Requirements: every required / referenced live building unlocks no later than its user and is either never replaced
  or has its successor in the OR list (port chain, Drydock/Naval Yard, Bicycle Shop/Manufacturing District, Fertilizer
  Plant/Materials Conglomerate, Electronics Store/Hypermarket, City Bistro/Universal Restaurant, Factory (Aircraft)/MIC,
  Military Airbase/Aerospace Complex). BUILDING_EFFECT_LAUNCH_SITE is the FreeBuilding of the National Aerospace Agency
  (NationalWonders line 4916, TECH_ADVANCED_ROCKETRY x80 <= VAB x84), live precedent for an AND gate on it exists
  (Regular line 49326). JPL is a Regular building (x80), so OSIRIS-REx's "1 JPL" is satisfiable by anyone.
  Every Bonus / PrereqBonuses gate is tradeable no later than the building's tech and its Earth supply survives
  obsolescence through ObsoletesToBuilding (Aircraft -> MIC, Tires -> Manufacturing District, Microchips / Punch Cards /
  Computers -> EMD, Hydrogen / Enzymes -> Chemicals District, Aluminum Wares -> Metals Megacomplex).
  TERRAIN_HILL / TERRAIN_PEAK in PrereqOrTerrain are special-cased in CvCity::isValidTerrainForBuildings (11 live uses of HILL).
  Homebrew's free Computers duplicates Factory (Computers) at the same tech (x81): an extra source, not a bypass.


## IG (ice giants) - reviewer F4

| file | Type | what was wrong | evidence | change |
|---|---|---|---|---|
| IG/XML/GameText/Modules/Horizons/Horizons_IG_CIV4GameText.xml | BUILDING_HZ_NEREID_PICKET_STATION (_PEDIA) | Last sentence "It was built to track other things." hints at something non-human watching the system; the brief forbids aliens in late-game text. | AUTHOR_GUIDE / BONUS_NOTES: "no faster-than-light travel, no other stars, no aliens". | "It was built to track rival fleets." |
| IG/XML/GameText/Modules/Horizons/Horizons_IG_CIV4GameText.xml | BUILDING_HZ_GLOBE_OF_MIRANDA (_PEDIA) | "Miranda, who looked on strangers for the first time and said 'O brave new world'" - in The Tempest she has already met Ferdinand (Act 1) before she says the line (Act 5) on seeing the Neapolitan court. | The Tempest, 1.2 vs 5.1. | "who on first seeing a crowd of strangers said" |

No XML changes. Validator (IG alone) after the edits: ERRORS 0, WARNINGS 0.


# Review log part F5 - batches UN (units) and PD (Civilopedia concepts and hints)

## Changes made

| file | Type / key | what was wrong | evidence | change |
|---|---|---|---|---|
| PD/XML/GameText/Modules/Horizons/Horizons_PD_CIV4GameText.xml | TXT_KEY_CONCEPT_HZ_SOL_OVERVIEW_PEDIA | Late-game text named faster-than-light travel, other stars and alien civilizations (as a disclaimer). The review brief says late-game texts must not mention them. | First sentence of the Sol 01 page: "Faster-than-light travel, other stars and alien civilizations are not part of the endgame:" | Removed that clause. The sentence now reads "...the game ends inside the Solar System: the technology tree stops in the Stellar era, and its last technology opens the Dyson Swarm victory." |

Validator after the change: `hz_validate.py staging/UN staging/PD` gives ERRORS: 0, WARNINGS: 0 (6 files, 74 text keys).

## UN: checked and found correct (no change)

Script: `S\review\f5\un_diff.py`, output in `un_diff.txt`. It compares each unit tag by tag with its source and each art define element by element. It reads only loaded modules: P2K_Multimaps_Test and zWIP have bLoad=0, and for each Type the last definition loaded wins.

- **Freighters (Cargo Tug, Bulk Freighter, Torch Freighter, Volatiles Tanker)**
  - None of them lists MAPCATEGORY_EARTH; each has all seven space categories.
  - The `<Actions>` block matches UNIT_FREIGHT exactly: MISSION_HURRY_PRODUCTION_CARAVAN, OUTCOME_HURRY_PRODUCTION_CARAVAN and an ADAPT_BUILDING_AND_UNIT_COSTS iYield in second place. Only the Constant differs: 2100, 3850 and 6300, each 70 percent of iCost.
  - The tanker uses `iBaseFoodChange` 1400 the same way UNIT_FOOD_FREIGHT does (594). In the installed-DLL source (`mapfix\c2c_src\at_2024_09\CvUnit.cpp`, lines 27754-27803), the food delivered is min(growth threshold minus stored food, iBaseFoodChange x hammer%), and only in the owner's city. That matches the Help text.
  - The other differences from UNIT_FREIGHT are deliberate and match notes_UN.md:
    - dropped trade, combat and military-support tags;
    - new sub-combat set, single-ship mesh group, moves 24, all-terrain movement;
    - iHurryCostModifier 10000 and iAdvancedStartCost -1;
    - port gates, Help text and flavours.
- **Port gates.** All are live P2K buildings. Each is restricted to its own body's category and unlocks at or before the unit's tech:
  - Cislunar Docking Bay x100, Lunar Launch Site x101, Martian Factory and Venus Carbonworks x104: Tug at x103, so the Mars and Venus gates open one column later;
  - Deep Space Docking Bay x115 (SOLAR_SYSTEM, so Jovian-body cities qualify too);
  - Titan Airport x115.
  - Each in-city chain resolves down to an auto-built colony core.
  - None of these buildings has an ObsoleteTech or a replacement.
- **Techs.** All enabled: x103, x111, x126, x112, x115, x128, x117, x119.
- **Combat ladder.** Each new unit sits sensibly beside the live P2K space units:
  - Titan Infantry 140 at x115: Planetary Infantry 130 at x112, Deep Space Infantry 150 at x117.
  - Assault Lander 150 at x117 against body defenders of 90-140.
  - Patrol Corvette 150 at x119 against Attack Ship 180 at x126.
  - Swarm Guardian 200 at x128, immobile.
- **Swarm Guardian.** `CvPlot::canTrain` (`RS\_dllsrc\CvPlot.cpp:12578`) applies no domain test in a city plot apart from area size, so DOMAIN_IMMOBILE trains in Lunar, Martian, Venusian and Titanic cities.
- **Art defines.**
  - Titan Infantry, Swarm Guardian and Torch Freighter are exact clones apart from Type and Button.
  - Bulk Freighter differs from the Seedship only in its three model paths (the Final Frontier ColonyShip).
  - Cargo Tug, Tanker and Corvette use the element set and order of Cislunar Worker. Model, scale, shadow and battle distance are as stated in the notes.
  - Assault Lander is Fusion Transport without the water wake, exchange angle and run sounds, and with spaceship sounds.
- **Text.** No FTL, other stars or aliens. ASCII only. The Help lines contain no numbers and describe the mechanics correctly. Titan figures (1.5 atm, about -180 C, 1/7 g, roughly 4x air density) are correct.

## PD: checked and found correct (no other change)

Script: `S\review\f5\pd_check.py` and `pd2.py`, output in `pd_check.txt`. Every numeric or mechanical claim was checked against live XML or the 2024-09 DLL source:

- **Dyson Swarm Coordinator:** cost 160,000; population 100; the Dyson Sphere in the city; Matrioshka Brain plus 5 McKendree Cylinders; VictoryPrereq.
- **World-size cylinder counts:** iBuildingPrereqModifier is -120, -80, -40, 0, +40, +80, +120 and +160, giving 2, 2, 3, 5, 7, 9, 11 and 13.
- **Wonders:** Sphere and Brain effects and prerequisites; Collector (2,000 research, power, array list); Relay (3,000 research, +50 percent).
- **Kardashev Ascension:** cost 6,000,000 against about 187k for the column before it; bTrade 0.
- **Colony-core food ladders:** every core totals 15,775 to 15,800; Nanotech 600; Transhuman 2,175 to 2,800; Stellar 13,000, which is 82 percent of the total.
- **Upkeep and health:** Lunar Base -1000 gold against -10 to -50 for the other cores; Martian core health -30.
- **Production chains:** Lunar Quarry and Mill +200 / +300 percent; FB7 chains 100 / 200 / 300 percent, the third needing power; the Helium Separation and Fabricator Swarm chains exclude each other.
- **National Wonders:** the Clarke Ring, Lagrange, Clearing House, Olympiad and Kessler wonders and all the body National Wonders say what their XML does.
- **Effect buildings:** the Dyson and Cislunar Economy effect buildings cover Earth and every space category.
- **Settlers:** the gates, the Rocket Fuel requirement and the terrain locks (Titan until Abyss Colonization, transneptunian space until Solar Ordnance).
- **Sun Scoop:** unlocks at Star Lifting and is built by the Magsail Worker and the Nanoworker.
- **Colony Hydroponics:** 12 tech steps.
- **Civic names:** all 11 match their live descriptions (Sol Federation, Sol Imperium, Habitat Autarky, Swarm Economics, and so on).
- **"Percentage bonuses multiply only tiles and trade routes":** confirmed. `CvCity::getYieldRate100` is base (plot + trade) x modifier + extra, and a building's YieldChange goes to `changeBuildingExtraYield100`. Building commerce, on the other hand, is part of the base commerce and is multiplied.


# Review log part F6 - batch EV (events)

Scope: 35 triggers, 108 events (105 choices + follow-ups), 185 text keys, event_art.tsv.
Checker: S\review\ev_check.py (output S\review\ev_out.txt); core comparison S\review\ev_core.py.

## Changes

| file | Type / key | what was wrong | evidence | change |
|---|---|---|---|---|
| EV\XML\GameText\Modules\Horizons\Horizons_EV_CIV4GameText.xml | TXT_KEY_EVENT_TRIGGER_HZ_MICROMETEOROID_BREACH_1 | Factual: a particle "no larger than an apple seed" (5-8 mm) is a meteoroid, not a micrometeoroid (conventionally below about 1 mm). | standard definition (micrometeoroid < ~1 mm; IAU meteoroid 30 um - 1 m) | "an apple seed" -> "a grain of sand" |

Validator after the change: `hz_validate.py staging/EV staging/HI staging/HR staging/HT` -> ERRORS 0, WARNINGS 0.
(EV alone reports 6 ERRORs "unknown building BUILDING_HZ_*": the six wonder tie-in triggers reference
Nobel Foundation / Tour de France / Yellowstone (HI), Gutenberg's Press / Royal Society (HR), Guide Michelin (HT).
All six exist; EV must ship together with those batches.)

## Verified (no change)
- All 35 triggers: iPercentGamesActive 100, iWeight non-zero, bShowPlot 0, bPickCity 1, iNumBuildings 1 with BuildingsRequired, no Python, no master-only tags; every choice with city effects has bPickCity on event and trigger; every gold amount has bGameSpeedScale; every trigger has at least one choice that cannot be greyed out.
- Milestones (12, iWeight -1): DLL `doEvents` fires weight == -1 via `trigger()` each turn while `isEventTriggerPossible`; `bRecurring` 0 + `isTriggerFired` (set in `applyEvent`) stops repeats -> once per player (no bGlobal). City pick = a city with the required building ACTIVE (`initTriggeredData`). Same pattern as core `*_DONE` triggers.
- Placeholders: TriggerTexts use only %s2 (city) and %s5 (building, set because iNumBuildings > 0 and a city is picked); WorldNews %s1 (own civ) / %s2; LocalInfoText %s2; no placeholder in any Description.
- Text: ASCII, no < > &, no [markup]; no FTL / other-star / alien content.
- event_art.tsv: 35 rows, exactly one per trigger, paths identical to EventArt.
- Referenced space buildings are live (colony cores are bAutoBuild, which buildings_all lists as not buildable); Jupiter milestone buildings are all Jupiter-system terrain-gated.
- Scale vs core: core Atomic events gain up to 28,000 / cost up to 14,000 gold; EV space hazards cost 3,000-15,000 and pay 5,000-30,000; iTechPercent 5-6 (core 5-90); research-percent triggers obsolete before Kardashev Ascension.

## Recommendations (not applied)
1. MATRIOSHKA_BRAIN_3 (3 settled Great Scientists = about +18 research) is a trap beside choice 1 (+2,500 research on the Brain) and choice 2 (60,000 culture). Same pattern, milder, for the "free scientists/engineers" choices of the Lunar, Venus, Jupiter and Plume triggers against 10,000-30,000 gold.
2. iHappyTurns gives TEMP_HAPPY = +1 happiness; in space cities with hundreds of happiness the "festival" choices are cosmetic.
3. iCulture is not game-speed scaled (city culture thresholds are): on Normal speed 3,000-6,000 culture puts a new colony at Refined/Elegant, 20,000-100,000 at Impressive-Tremendous. Core does the same (35,000 on an Ancient event).
4. Dyson Swarm Coordinator epilogue: the building is the victory carrier; its event fires in the same player turn (city doTurn then doEvents) but the game ends at the turn's victory test, so the rewards are probably moot.
5. Nobel text says the Foundation "named" the laureates; strictly the prize committees choose and the Foundation administers. Acceptable game abstraction.
6. COMET_CAPTURE trigger text says "tugs based at" the city, but two of its five gate buildings (Deep Space Orbital Base, Cometary Volatile Refinery) are not tug bases.


# F7 - text review (Earth batches HP HA HC HR HI HT HN; read-only scan of IG UN EV PD)

Scan script: S\review\textscan.py (745 strings in all staged GameText files). No non-ASCII, stray '%', markup, doubled
spaces/words, empty strings, out-of-range pedia lengths or 3+ sentence Strategy texts. Late-game-word hits all judged
acceptable (see report). Fact-check: all 138 Earth Civilopedia entries read; doubtful claims searched on the web.

| file | key | what was wrong | evidence | change |
|---|---|---|---|---|
| HA\XML\GameText\Modules\Horizons\Horizons_HA_CIV4GameText.xml | TXT_KEY_BUILDING_HZ_SHIPSHEDS_OF_ZEA_PEDIA | "Since 2002 the Zea Harbour Project" - start year disputed: the project's own preface says investigations began in 2001 | https://tidsskrift.dk/MoDIA/article/download/122891/169983/257830 (2001) vs Wikipedia mirror (2002) | "Since the early 2000s the Zea Harbour Project" |
| HC\XML\GameText\Modules\Horizons\Horizons_HC_CIV4GameText.xml | TXT_KEY_BUILDING_HZ_CIPHER_OFFICE_PEDIA | Sentence placed Polybius in the fourth century BC with Aeneas Tacticus; Polybius lived c. 200-118 BC | https://en.wikipedia.org/wiki/Polybius_square | "and two centuries later the historian Polybius described a grid" |
| HC\XML\GameText\Modules\Horizons\Horizons_HC_CIV4GameText.xml | TXT_KEY_BUILDING_HZ_BATHS_OF_CARACALLA_PEDIA | "admission was free" stated as fact; sources conflict (free vs a nominal fee) | https://www.historyskills.com/classroom/ancient-history/baths-of-the-caracalla and fee claims in search results | "admission was free or nearly so" |
| HP\XML\GameText\Modules\Horizons\Horizons_HP_CIV4GameText.xml | TXT_KEY_BUILDING_HZ_SCHONINGEN_SPEARS_PEDIA | "Between 1994 and 1999" - spears were excavated 1994-1998 (Thieme) | https://doi.org/10.1371/journal.pone.0287719 ; https://popular-archaeology.com/?p=3420 | "Between 1994 and 1998" |

Validator after edits (HP HA HC HR HI HT HN): files 14, new buildings 138 (WW 108, regular 30), text keys 414, ERRORS 0 WARNINGS 0.


---

# Second pass (2026-11-10): HL, RS, XX

Forks: F8 HL, F9 RS, F10 XX (XX is generated by tools/gen_xx.py - findings only, not edited).
Final validator, all 14 folders together (`hz_validate.py staging/XX staging/PD staging/HP staging/HA staging/HC staging/HR
staging/HI staging/HT staging/HN staging/HL staging/IG staging/RS staging/UN staging/EV`):
33 files, 206 buildings (WW 110, NW 14, regular 82), 108 events, 35 triggers, 927 text keys - ERRORS: 0   WARNINGS: 0.

## Reviewer changes

| file | Type | what was wrong | evidence | change |
|---|---|---|---|---|
| PD/XML/GameText/Modules/Horizons/Horizons_PD_CIV4GameText.xml | Sol victory page (cylinder paragraph), hint 6, Sol deep-space page | PD said the Coordinator's cylinder count scales with world size (2 ... 13). integrate.py applies `coordinator_fix(apply=True)` (bForceNoPrereqScaling on BUILDING_DYSON_SWARM_COORDINATOR and BUILDING_SOLAR_DYSON_SPHERE), so after integration it is five / three on every size; PD would ship stale and contradict the XX overview (F10 item 5). | tools/integrate.py lines 185-217, 262. | Paragraph -> "The cylinder counts are the same on every world size: five for the Coordinator, three for the Dyson Sphere. ..."; hint "- more cylinders on maps larger than Standard" -> ", on every map size"; "on a Standard map" -> "on any map size". |

## Needed from the lead (not editable here)

* **Regenerate XX after this pass.** Its legacy page still says Ironmasters' Institute builds Foundry and Factory "25 percent
  faster" (F8 set 10) and Megalithic Heritage Trail gives culture "from every Monument" (F8 extended it to the replacement chain).
* **F10's eleven gen_xx.py text corrections** (table in F10 below), the most important being the legacy page / hint 2
  statement about obsolete members, which is the reverse of what the DLL does.
* **HL obsolete-member waiver (F8 + F10, design decision):** obsolete set members stop being required, so Cradle of Humankind
  becomes buildable by anyone from x24, Megalithic Heritage Trail from x66, Ironmasters' Institute from x129, and four more
  sets shrink. Options: accept; give each affected set at least one never-obsoleting member; or drop one member's ObsoleteTech.
* **Map script:** nothing is staged in final/PrivateMaps, so integration leaves the live C2C_Sol.py that places no Uranus /
  Neptune plots - all of IG (and the XX "Horizons 5" page) is unreachable on a generated map until a fixed script is staged.


## F8 - batch HL (12 legacy-set National Wonders)

Scripts: `S\review\f8\hl.py` (set members, completability), `env.py` (live NW/WW envelope, NW cost conventions), `dump.py`
(effects + Strategy + pedia side by side), `stele.py` (Monument successor chain).

| file | Type | what was wrong | evidence | change |
|---|---|---|---|---|
| HL/Modules/Horizons/Horizons_HL_CIV4BuildingInfos.xml | BUILDING_HZ_LEGACY_MEGALITHS | Signature reward is +2 culture on BUILDING_MONUMENT only (`GlobalBuildingExtraCommerces`). Monument is replaced by the Stele (x10, i.e. before the NW's own tech x25), then by Funerary Services (x66), and obsoletes into the Stele at Modern Sanitation (x66). A replaced building yields no commerce, so the reward skipped every city with a Stele from the start and was gone everywhere at x66, on a permanent NW. That contradicts the Strategy ("every Monument in your empire"). | Live BUILDING_MONUMENT: `ReplacementBuildings` STELE, FUNERARY_SERVICES, HIGH_TECH_CULTURAL_ENRICHMENT; `ObsoleteTech` MODERN_SANITATION, `ObsoletesToBuilding` STELE. Stele x10 -> Funerary Services x66 -> High-Tech Cultural Enrichment x116 (never obsoletes). CvCity::getBuildingCommerceByBuilding returns 0 when `!isActiveBuilding`. | Added three more `BuildingExtraCommerce` entries with the same +2 culture: BUILDING_STELE, BUILDING_FUNERARY_SERVICES, BUILDING_HIGH_TECH_CULTURAL_ENRICHMENT. Only one link of the chain is active per city, so nothing double-counts. Strategy: "Every Monument in your empire yields extra culture" -> "Every Monument in your empire, and every stele or funerary building that later takes its place, yields extra culture". |
| HL/Modules/Horizons/Horizons_HL_CIV4BuildingInfos.xml | BUILDING_HZ_LEGACY_IRON | `GlobalBuildingProductionModifiers` Foundry +25 and Factory +25. Every one of the 150 live uses of this tag (NW and WW, all eras) is exactly 10, so 25 is 2.5 times that with no precedent. | env.py over all live buildable NW/WW: 150 values, all 10 (Captured Fire, Cahokia, Nok, Great Mosque of Djenne, Travel Agency, the HN wonders ...). | 25 -> 10 on both entries. The Strategy text names no number and stays accurate. The host city's own +10 percent production is unchanged. |

Validator for all 14 staged folders together after the change: 33 files, 206 buildings (WW 110, NW 14, regular 82),
108 events, 35 triggers, 927 text keys - ERRORS: 0   WARNINGS: 0.

**Checked and correct.**
- **The set tag is empire-wide.** `PrereqAmountBuildings` is tested in CvPlayer::canConstruct against `CvPlayer::getBuildingCount`, the owner's count over all cities, so a set means "own every member anywhere". It does not force the members into one city, as notes_HL intends.
  - Wonders are exempt from map-size scaling (`getBuildingPrereqBuilding` returns the raw 1 when `isLimitedWonder(prereq)`).
  - Dormant or replaced members still count, because setDisabledBuilding does not touch the counts. Mount Wilson and James Webb going dormant under Blackened Skies is therefore harmless.
  - The test only gates construction; nothing re-checks it after the NW is built.
- **Every member is a World Wonder,** either live and buildable (Stonehenge, Library of Nineveh, Hammurabi Stele, Via Appia, Isaac Newton's College, Church-Turing Thesis, Svalbard, James Webb, CERN) or staged in HP/HA/HC/HR/HI/HT/HN.
- **All 12 sets are completable.** Each NW's PrereqTech equals its latest member's tech, and no member obsoletes before the last member unlocks. The tightest window is the Cradle: open x9, Laetoli obsoletes x19.
- **Every signature tag works as notes_HL says.** `iGlobalHappiness`, `iGlobalMaintenanceModifier`, `iWorkerSpeedModifier`, `iGlobalGreatPeopleRateModifier`, `GlobalBuildingProductionModifiers`, `iGlobalTradeRoutes`, `GlobalCommerceModifiers`, `iGlobalHealth` and `GlobalBuildingExtraCommerces` are player-wide. The Observatories' `CommerceModifiers` and free scientists are local, as the notes admit. `iFreeTechs` is a one-off grant on completion.
- **Positional lists match the Strategy texts:**
  - Canals: gold 6.
  - Computing: research 5 local, +4 global.
  - Flight: culture +3 global.
  - Observatories: research +25 percent.
  - Physics: research 20.
  - Ironmasters: production +10 percent.
  - Cradle: food 2.
- **NW conventions hold.** `iMaxPlayerInstances` 1, `bNeverCapture` 1, `iHurryCostModifier` 100, no `iConquestProb` (as live NWs), costs on the table, and cost ratings inside the per-era live NW spread.
- **Text is clean.** ASCII only, pedia entries 125-130 words, Strategy texts of one or two sentences with no digits.
- **Pedia facts spot-checked and correct.** Laetoli at 3.6 million years; Oldowan at about 2 million; Sibudu bedding, glues and arrows; Stonehenge's axis; Newgrange older than the Great Pyramid; Hammurabi about 1754 BC with 282 laws; Via Appia 312 BC; Pantheon about AD 126; Royal Society 1660, Oldenburg and Transactions 1665; Principia 1687; Encyclopedie from 1751; SS Great Britain 1843; Brooklyn Bridge 1883; Suez 1869 and 1956; Panama 1914 and 1999; Church and Turing 1936; Colossus 1944; Homebrew 1975; Montgolfier November 1783; Wright 17 December 1903; VAB 1966; Yellowstone 1872; Svalbard 2008; Hooker telescope 1917; Arecibo 305 m, 1963 and 1974; JWST December 2021 with 18 segments; CERN 1954 and Higgs 2012; LIGO September 2015; NIF December 2022 with 192 beams.

**Defect not fixed (needs a decision on the set definitions).** Members that obsolete are waived: canConstruct skips any prerequisite with `currentTeam.isObsoleteBuilding(eBuildingX)`, and an obsolete wonder is removed anyway. So a set shrinks as its members obsolete, and once all of them have obsoleted the legacy NW needs nothing at all and any player can build it. That breaks the "only for the owner of the set" design:
- **Cradle of Humankind:** free for everyone from x24 (Copper Working plus Masonry), a 100-hammer +1 happiness in all cities.
- **Megalithic Heritage Trail:** free from x66 (Stonehenge obsoletes; Nabta x35 and Newgrange x42 go first).
- **Ironmasters' Institute:** free from x129 (Teleportation).
- **Partial shrinkage:** Tablets loses Nineveh at x72, Rome is reduced to the Pantheon from x66, Letters to the Royal Society from x82, Conservation loses Svalbard at x122.

No XML-only fix keeps both the permanence and the exclusivity: an ObsoleteTech on the NW would also strip the legitimate owner. The options are:
- (a) accept it;
- (b) choose sets with at least one never-obsoleting member;
- (c) remove the ObsoleteTech of one member per affected set (Sibudu or Olduvai; Newgrange or Nabta; Brooklyn Bridge), which changes another batch's design.

**Recommendations (not applied).**
1. **House of Tablets:** Hammurabi Stele of Laws needs state religion Mesopotamism and never obsoletes, so a player without that religion can complete the set only by capturing the Stele, and never if nobody builds it. The author flagged this too. Consider a non-religious Mesopotamian member.
2. **Early or high signature values,** each set-gated and inside the World Wonder range:
   - Tablets' -10 percent global maintenance at x27 (earliest live use is x48).
   - Cradle's +1 global happiness at x9 (earliest live use x31).
   - Letters' +15 percent global great-people rate (live NWs give 5-10; WWs 10-50).
3. **Pedia texts:** every entry ends with a game-mechanics sentence ("It requires ..."), which the author guide forbids in Civilopedia text. It is harmless but redundant with the Strategy text.

**Residual risks.**
- The DLL source is the GitHub master, not the September 2024 build that is installed.
- Untested in game: whether the AI ever pursues the sets, and that `iFreeTechs` fires once on a module NW.

## F9 - batch RS (14 manufactured bonuses, 32 buildings)

| file | Type | what was wrong | evidence | change |
|---|---|---|---|---|
| RS/Modules/Horizons/Horizons_RS_CIV4BuildingInfos.xml | BUILDING_HZ_QUANTUM_DATA_CENTRE | `BonusCommercePercentChanges` (Room-Temperature Superconductors) research = 10, meant as "+research percent" (notes_RS web table; Strategy "raise its research further"). The tag is flat commerce in hundredths, so 10 = +0.1 research - effectively nothing. | CvCity.cpp `getBuildingCommerce100 = 100*getBuildingCommerce + getBonusCommercePercentChanges + ...`; per-building `iExtraRate100 += kBuilding.getBonusCommercePercentChanges(...)`. Live values of this tag: 1,276 entries, all 100-1000 (100 x1194, 200 x38); none below 100. | 10 -> 200 (+2 research, about 13 percent of the building's 15 base research; a value used 38 times live). Strategy still accurate. |
| RS/Modules/Horizons/Horizons_RS_CIV4BuildingInfos.xml | BUILDING_HZ_LIGHTSAIL_COURIER_PORT | Same defect: ZBLAN Optical Fiber gold = 10 (= +0.1 gold), meant as "+gold percent". | as above | 10 -> 200 (+2 gold, 10 percent of its 20 base gold). Strategy ("earns more gold with ZBLAN") still accurate. |
| RS/XML/GameText/Modules/Horizons/Horizons_RS_CIV4GameText.xml | TXT_KEY_BUILDING_HZ_DEUTERIUM_FRACTIONATOR_STRATEGY | "Deuterium speeds the Diamond Rain Dredge" - reads as faster construction; the XML gives the Dredge +5 production while it has deuterium (`BonusYieldChanges`), it does not build faster. | Dredge XML `BonusYieldChanges` BONUS_HZ_DEUTERIUM 0/5; no BonusProductionModifiers on the Dredge. | -> "Deuterium raises the output of the Diamond Rain Dredge". |

Validator after the changes, all batches together (XX PD HP HA HC HR HI HT HN HL IG RS UN EV): 33 files, 206 buildings
(WW 110, NW 14, regular 82), 108 events, 35 triggers, 927 text keys - ERRORS: 0   WARNINGS: 0.

**Checked and correct (no change).** Bonuses: all 14 carry exactly the live seven-tag manufactured pattern
(BONUSCLASS_MANUFACTURED, TechReveal = TechCityTrade, no placement tags), plus `iHealth` 1 (Cultured Meat, Orbital
Biologics) / `iHappiness` 1 (Deep-Atmosphere Diamond) as precedented live; every TechCityTrade equals its first producer's
PrereqTech, so no good is inert when first made. Web (script `S\review\f9\rs_check.py`, dump `rs_dump.txt`): every
consumer has a producer; no building requires its own product; no producer requires any bonus; every bonus-requiring
consumer unlocks after its producer (Reservoir x105 / ice x101, Print Yard x104 / regolith x102, Courier Port x119 / film
x117, Bioplastics x116 / tholins x115, Anvil Lab x130 / diamond x126, Plasma Forge x134 / plasma x132, Grid x105 /
superconductors x94, Backbone x109 / fibre depot x108, Clinic x112 / biologics terminal x111, Data Centre x112 / qubits x107).
Every in-city prerequisite (Factory, Hydroponics Lab, Quantum Lab, Cloud Server, Commercial Spaceport, Starport, the
FB4 Sinter Works, FB5 Aerostat Anchorage and Cryogenic Chemistry Institute, the five colony cores) is live, has no
ObsoleteTech and no ReplacementBuildings, and unlocks before the building; cores are bAutoBuild with no terrain gate.
Terrain gates use the live nested PrereqOrTerrain path and each gated terrain carries the building's map category
(giant planets and icy moons SOLAR_SYSTEM+JOVIAN, TITAN = TITANIC, SUN / MERCURY / INNER_SOLAR_SYSTEM = SOLAR_SYSTEM).
Positional lists match every Strategy text. Space costs end in 55 within the house bands (Nanotech 4555-4955, Transhuman
6355-6755, Stellar 12855-13255), ratings 1/1/1/1, hurry 10000, conquest 66; no production modifier above 20. Numbers vs
live same-era buildings: only flag is the Reservoir's +3 food with Cryogenic Nitrogen (Nanotech p90 1) - the nitrogen
arrives in the Transhuman era and space cities eat thousands of food, so accepted. Text: ASCII, no stray markup, no
FTL / other stars / aliens; bonus and building pedia facts spot-checked (Urey 1931, LCROSS/Cabeus 2009, ZBLAN Rennes
1970s, IKAROS 2010, LightSail 2 2019, Sagan/Khare 1979, Ross 1981, SLAC 2017, Onnes 1911, Bednorz-Mueller 1986, Post 2013,
Singapore 2020, NBS diamond anvil 1958, Kao-Hockham 1966, IBM cloud quantum 2016, LIPA 2008, AmpaCity 2014, Huygens 2005,
Pioneer Venus 1978, HAVOC 2014, ALPHA 2021, Antwerp bourse 1893, Criswell, Parker Solar Probe 2018).

**Recommendations (not applied).**
1. Ice-Fed Hydroponics Reservoir: its `BonusHealthChanges` for Orbital Biologics is unreachable under the batch's own
   no-sharing model (Biologics exist only in cislunar and Earth cities, which cannot get Water Ice), yet the Strategy
   promises it. Either drop the bonus line and the clause, or accept it as a shared-resources-only effect. The Reservoir
   is also listed (red) in Martian, cislunar and plain deep-space cities that can never get ice (author's item 2).
2. Stellar Plasma Forge Strategy says to build it "in your main shipyards and megastructure builders"; without
   cross-body sharing it only works in inner-system cities that own or connect to a Coronal Plasma Siphon.
3. Lightsail Courier Port pedia names Breakthrough Starshot (an interstellar probe project) - the text itself mentions
   no other star; acceptable, but swap the example if the no-other-stars rule is read strictly.
4. Importer counts: `PrereqAmountBuildings` 1 scales with world size and with importers already owned (author's note),
   so on Giant / Gigantic maps the first importer needs 2 producers.

**Residual risks (need the game).** Whether plot groups connect bodies across space terrain (if they do, the importers
become redundant gold buildings - nothing breaks); the Uranus / Neptune off-grid bug on C2C_Sol leaves only Jupiter and
Saturn for the gas-giant producers (still satisfiable); Titan has few plots, so the Titan chain (Harvester, Condensery,
Bioplastics) needs a Titan city at all; the three FutureBuildings prerequisites tie RS to that module.

## F10 - batch XX (generated catalogue: 7 concept pages, 8 hints) - read-only review

All XX text is generated by `tools/gen_xx.py`; nothing was edited. Each row gives the fix as a change to the generator's wording.
Check script: `S\review\f10_check.py` (output `S\review\f10_out.txt`). DLL references are to the GitHub master copy in `S\dllsrc`.

| file | key | what is wrong | evidence | suggested fix (not edited, generated) |
|---|---|---|---|---|
| XX GameText | TXT_KEY_CONCEPT_HZ_PACK_LEGACY_PEDIA | "A wonder that has gone obsolete no longer counts, so a set has to be finished while all its members are still in use." This is the opposite of what the engine does: an obsolete member is no longer *required*. | `CvPlayer::canConstructInternal` (dllsrc CvPlayer.cpp 6930-6940, again at 6995-7002) checks a `PrereqAmountBuildings` member only `if (!currentTeam.isObsoleteBuilding(eBuildingX) && getBuildingCount(...) < needed)`. `CvTeam::isObsoleteBuilding` becomes true when the team learns the member's ObsoleteTech (CvTeam.cpp 6156). Member ObsoleteTechs from the final XML: **Cradle** - all three obsolete by x24 (Sedentary Lifestyle x19, Copper Working x24, Masonry x24). **Megaliths** - all three (Calendar x35, Theology x42, Modern Sanitation x66). **Ironmasters** - all three (Logistics x76, 3D Printing x91, Teleportation x129). **Rome** - 2 of 3, leaving only the Pantheon. **Letters** - 2 of 3, leaving only the Royal Society. **Tablets** - Nineveh (x72). **Conservation** - Svalbard (x122). | Rewrite to: "A member that has gone obsolete for you is no longer required: once you know the technology that retires it, the set asks only for its remaining members." **HL design defect (HL owner):** once every member is obsolete, a set needs no wonders at all, so Cradle (from x24), Megaliths (from x66) and Ironmasters (from x129) become free National Wonders for every civilization. Possible fixes: give each legacy wonder an ObsoleteTech no later than its first member's, or choose members that never obsolete. |
| XX GameText | TXT_KEY_HZ_PACK_HINT_2 | "A World Wonder that has gone obsolete no longer counts toward a legacy set, so finish a set while its members are still in use." False for the same reason. | Same as above. | Replace with, e.g., "A legacy set only asks for members that are still in use: once a member goes obsolete for you, the set no longer requires it." Revisit after the HL design is settled. |
| XX GameText | TXT_KEY_CONCEPT_HZ_PACK_LEGACY_PEDIA (Planning) | "If a rival finishes one member first, the set stays open to you only by taking that city." Also false once that member goes obsolete for you. | Same as above. | Append "or until that member goes obsolete for you", or drop the sentence. |
| XX GameText | TXT_KEY_CONCEPT_HZ_PACK_OVERVIEW_PEDIA | "108 World Wonders ... each on a technology that had no wonder - or no building - of its own." At least 9 new wonders share their tech with an existing ordinary (non-culture, non-group) World Wonder. 6 more share it with civilization-culture or group wonders, and 2 ordinary buildings sit on techs that already had buildings. | `survey/buildings_all.tsv`, buildable live WWs on the same PrereqTech: Dujiangyan / Canal Systems (Baray, Hammam); Baths of Caracalla / Sanitation (Pir-e Naraki); Mont-Saint-Michel / Architecture (Leaning Tower, Porcelain Tower, St Mark's); Qhapaq Nan / Mountaineering (Machu Picchu); Uraniborg / Astronomy (Copernicus' Observatory); Panama Canal / Civil Engineering (Gateway Arch); Hoover Dam / Hydroelectricity (Three Gorges Dam); Arecibo / Radio Astronomy (SETI Program); Tower of Jericho / Sedentary Lifestyle (the Ancient Way group wonders). Ordinary buildings: Specimen House / Taxonomy (folklore buildings), Life Support Demonstrator / Advanced Environmental Systems (cislunar buildings; no Earth building). | Soften to "most of them on a technology that had no wonder of its own", or drop the clause. |
| XX GameText | TXT_KEY_CONCEPT_HZ_PACK_OVERVIEW_PEDIA | "Completion pictures for 26 space wonders that had none." Only 21 of the 26 are space wonders; 5 are Earth-only National Wonders. 17 of the 26 are National Wonders. | `content/fb_wonders_no_splash.tsv`: 5 rows have map_categories EARTH (the FB3 "Stellar" NWs); 17 rows are NW, 9 are WW. | Change to "26 late-era FutureBuildings wonders (most of them in space) that had none". |
| XX GameText | TXT_KEY_CONCEPT_HZ_PACK_OVERVIEW_PEDIA | "A rebuilt Sol map script (see Sol 12)" and "fills in Uranus and Neptune". Both are only true if a fixed map script ships. | `S\final\PrivateMaps\` does not exist. `integrate.py install` then prints "nothing staged in final/PrivateMaps (left as it is)", leaving the live `PrivateMaps\C2C_Sol.py`, which places Uranus and Neptune off the grid (F4 finding; horizons-pack memory). `mapfix\v2\C2C_Sol.py` and `mapfix\C2C_Sol_patched.py` both place them. | Not a generator bug. Integration must stage a fixed `final\PrivateMaps\C2C_Sol.py`, or the bullet and the whole of Horizons 5 promise content that cannot be reached on a generated Sol map. |
| XX GameText | TXT_KEY_CONCEPT_HZ_PACK_OVERVIEW_PEDIA vs PD | "The Solar Dyson Sphere and the Dyson Swarm Coordinator now ask for the same number of McKendree Cylinders on every world size." This is true only after `integrate.py coordinator_fix` (adds `bForceNoPrereqScaling`), and it contradicts two PD texts. | PD `TXT_KEY_CONCEPT_HZ_SOL_VICTORY_PEDIA`: "The cylinder counts are for a Standard map and scale with world size: the Coordinator needs 2 on Duel and Tiny, 3 on Small, 7 on Large, 9 on Huge, 11 on Giant and 13 on Gigantic." PD `TXT_KEY_HZ_HINT_6`: "... five Deep Space McKendree Cylinders in your empire - more cylinders on maps larger than Standard." | XX is right if the fix ships; **PD is stale (PD owner):** drop the per-size sentence and the "more cylinders" clause. |
| XX GameText | TXT_KEY_CONCEPT_HZ_PACK_ICE_GIANTS_PEDIA | "the named world must lie inside your borders within the city radius". Misleading for the "moons of Uranus" list: Oberon Crater-Floor Depot, Ariel Chasma Canopy, Miranda Corona Institute, Messina Chasmata Redoubt (Titania) and the Globe of Miranda all gate on TERRAIN_UMBRIEL, the only Uranian moon terrain. A player will look for Oberon or Miranda, which do not exist on the map. | IG XML `PrereqOrTerrain`: all six "moons of Uranus" entries list only TERRAIN_UMBRIEL. Nereid Picket Station gates on TRITON and is listed under Triton, which is correct. | In `page_ice`, label the section "The moons of Uranus (all need Umbriel inside the city's borders)", or print each entry's gating terrain instead of saying "the named world". |
| XX GameText | TXT_KEY_HZ_PACK_HINT_5 | "Space-age trade goods such as Water Ice and Deuterium ... A terminal building on Earth can bring them down." Water Ice has no Earth terminal: its only terminal is the Venusian Ice Freight Dock. 7 of the 14 goods have no terminal at all. | RS XML: terminals (ExtraFreeBonuses + PrereqAmountBuildings) are Alloy Downport, Biologics Terminal, Deuterium Terminal, Diamond Exchange, Fiber Receiving Depot and Plasma Receiving Station (Earth), plus VENUS_ICE_DOCK (MAPCATEGORY_VENUSIAN). | Change to "such as Deuterium and Orbital Biologics", or "Some of them can be brought down to Earth by a terminal building." |
| XX GameText | TXT_KEY_CONCEPT_HZ_PACK_TRADE_GOODS_PEDIA | "Like every space building, the producers cannot realistically be hurried with gold." Three producers are Earth buildings with `iHurryCostModifier` 100. | Cultured Meat Vats, Superconductor Tape Works and Qubit Fabrication Plant are MAPCATEGORY_EARTH, hurry 100. All 13 Earth RS buildings use 100; all 19 space ones use 10000. | Change to "the space producers". |
| XX GameText | TXT_KEY_CONCEPT_HZ_PACK_EVENTS_SHIPS_PEDIA | Of the 17 hazard and windfall events, "each offers at least one answer that costs nothing". False for most hazards: their gold-free answer costs disorder, population or health. | Micrometeoroid (-1 pop / gold / 2 turns disorder), Debris Cascade (2 turns disorder / gold / gold + Ion Beams), Regolith Dust (gold / -1 pop / -1 health), Solar Storm, Venus Storm, Titan Monsoon, Jovian Radiation and Tether Resonance (1 turn disorder / gold / tech-gated or gamble). | Change to "each offers at least one answer that needs no gold". |
| XX GameText | TXT_KEY_CONCEPT_HZ_PACK_TRADE_GOODS_PEDIA | Minor: "Each further copy of a terminal needs one more producer in your empire." On Giant and Gigantic maps even the first copy needs 2 producers. Terminals also need power, which the page does not say. | `CvPlayer::getBuildingPrereqBuilding`: world-size modifier (Giant +120, Gigantic +160) is applied before the multiplication by (1 + copies). RS terminals have `bPrereqPower` 1. | Optional: "... one more producer (more on the largest maps); terminals also need power." |
| XX GameText | TXT_KEY_HZ_PACK_HINT_3 / HINT_4 | Minor wording. Hint 3 says the pages list "every ... event", but Horizons 7 names only the milestones and wonder events and summarises the 17 hazards. Hint 4 implies one moon or the planet unlocks all of that world's buildings; each building needs its own terrain (planet, Umbriel or Triton). | Same evidence as the rows above. | Optional rewording. |

Checked and correct:
- **Wonder pages (Horizons 2 and 3).** All 108 WW and 30 ordinary Earth buildings appear exactly once. Each has the right name, the English name of its PrereqTech, its era section (from the tech's Era) and its class.
- **Legacy page.** For all 12 sets the members match the `PrereqAmountBuildings` lists and the tech matches. Every signature reward matches its tag and value: iGlobalHappiness 1, Monument +2 culture, iGlobalMaintenanceModifier -10, iWorkerSpeedModifier 30, iGlobalGreatPeopleRateModifier 15, Foundry/Factory production +25, iGlobalTradeRoutes 1, global research 4 percent, global culture 3 percent, iGlobalHealth 2, local research +25 percent with 2 free Scientists, and iFreeTechs 1. "Built once" (iMaxPlayerInstances 1), "never obsolete" and "culture plus, in most cases, GP points" (11 of 12) are all true.
- **Ice-giant page.** All 24 IG entries are listed with the right tech and the right NW/WW label. Every one needs BUILDING_SPACE_COLONY_DEEP_SPACE, and the planet sections match the terrain gates. "Several trade goods are made here too" is true: Deuterium Fractionator and Diamond Rain Dredge gate on Uranus or Neptune, and the Icy Moon Ice Quarry on Umbriel or Triton.
- **Trade-goods page.** For all 14 goods, the technology shown (TechReveal = TechCityTrade) and the made-by / brought-in-by / required-by lists match the RS XML. "A spaceport or colony core in its own city" matches the terminal gates.
- **Events page.**
  - 35 triggers = 12 milestones (`iWeight` -1, building lists match the named milestones) + 17 space events + 6 wonder events.
  - The No Events statement is true for the milestones as well: `CvPlayer::doEvents` returns at once under GAMEOPTION_NO_EVENTS.
  - The freighter, tanker, port and "never go down to Earth" statements match UN.
- **Overview.** All counts (108 / 30 / 12 / 24 / 14 / 32 / 35 / 8 / 12 Sol pages) are right.
- **Links, characters, late-game content.** Every `[LINK=...]` target exists, and the only markup used is BOLD, NEWLINE, PARAGRAPH, LINK and ICON_*. There are no forbidden characters and no faster-than-light travel, other stars or aliens.
- **Reviewer prerequisite fixes.** The reviewer's OR-list changes (Van Eyck, Babylonian Kitchen, Apiary, Dujiangyan, Lion-Man) are not described on any XX page, so nothing goes stale.

Outside XX, noted for the owners:
- **PD Sol 12** (`TXT_KEY_CONCEPT_HZ_SOL_MAP_PEDIA`) says the outer-system corners hold only Jupiter and Saturn. Both candidate map scripts also place Uranus and Neptune, so the page should be updated to match whichever script ships.
- **PD cylinder statements**: see the table above.
- **HL obsolete-member waiver**: see the table above.


---

# Coordinator follow-ups to the review (2026-11-10, after the second pass)

| item | decision | where |
|---|---|---|
| HL obsolete-member waiver (F8 / F10) | Each set now has at least one member that never goes obsolete. Three wonders lost their ObsoleteTech and became the "anchors" of their sets: Laetoli Footprints (Cradle of Humankind), Nabta Playa (Megalithic Heritage Trail), Brooklyn Bridge (Ironmasters' Institute). Their effects are small enough to stay all game (recon XP + 1 culture; 2 research, 1 culture, 1 scientist point; the bridge already lasted to x129). Strategy texts of Laetoli and Nabta Playa updated. gen_xx.py stops if a set ever has no permanent member. | tools/fix_legacy_anchors.py (idempotent; edits staging/HP and staging/HI) |
| XX text corrections (F10, all eleven) | Applied in the generator: legacy page and hint 2 now state the waiver correctly and name each set's permanent members; Ironmasters 10 percent (checked against the XML value); Megaliths reward covers the Monument chain; overview wording (most wonders on a tech without one; 26 late-era wonders, most in space); Uranian moons section says the map shows them as Umbriel; hint 5 uses Deuterium and Orbital Biologics; only the space producers are hurry-locked; terminals need power; hazards offer an answer that needs no gold. | tools/gen_xx.py |
| House of Tablets needs the religion-locked Hammurabi Stele | Kept (flagged by author and reviewer as a judgement call); the catalogue line now says the Stele is a wonder of the Mesopotamism religion. | tools/gen_xx.py SET_NOTES |
| F6 rec. 6 (comet text "tugs based at") | Reworded to "ships sent out from"; generator patched too. | staging/EV text + _work/gen_ev.py |
| Megastructure counts | The installer now removes world-size scaling from both the Coordinator (5) and the Dyson Sphere (3); PD text follows. | tools/integrate.py SCALING_FIXES |
| Map script | mapfix/v2/C2C_Sol.py is staged to final/PrivateMaps by tools/assemble.py and installed with a backup of the old script. | tools/assemble.py, tools/integrate.py install_map |
| Not changed (recorded for the user) | Kew Gardens +3 health, Haber-Bosch +5 percent food, RepRap free Makerspace, the trap choices in some events, Assault Lander confined to its body, Swarm Guardian without a building gate, Ice-Fed Reservoir's unreachable biologics bonus. | - |
| IG Triton pedia: 'More than a hundred dark streaks' | Hedged to 'Scores of dark streaks' (reviewer suggestion); XML only, _work/gen_ig.py still has the old wording. | staging/IG text |
