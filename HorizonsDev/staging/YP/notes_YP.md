# Batch YP - Preparedness (round 8 "Crescendo") - notes

Author `r8-yp`, 2026-11-14. Guide sections 3.4 and 9.1; facts `content\r8\ENGINE_FACTS_R8_SOCIETY.md` 2 and 9.2.
`DLL` = `HZ\engine\c2c\Sources`.

## Files

| file | what |
|---|---|
| `preparedness_block.md` | the blocks other batches use (building / specialist / civic source, event and Python reads) |
| `Modules\Horizons\Horizons_YP_CIV4PropertyInfos.xml` | `PROPERTY_HZ_PREPAREDNESS`: decay 3 percent, drain population / 10, 7 levels |
| `Modules\Horizons\Horizons_YP_CIV4BuildingInfos.xml` | 7 level buildings `BUILDING_HZ_PREPAREDNESS_<LEVEL>` + 3 space source buildings |
| `XML\GameText\Modules\Horizons\Horizons_YP_CIV4GameText.xml` | 30 texts (6 property keys, 1 shared pedia, 7 level names + strategies, 3 x name / pedia / strategy) |
| `art_YP.tsv` | 1 glyph (font row 12 cell 16) + 7 level icons + 3 building icons |
| `_work\gen_yp.py` | the table; writes everything above except the block file and these notes |
| `_work\verify_yp.py` | checker + solver simulation + read-only survey of other batches' Preparedness sources |

Last runs (after the review fixes, 2026-11-14): `hz_validate.py staging\YP` -> `ERRORS: 12   WARNINGS: 26` (3 x
the fixed Type `PROPERTY_HZ_PREPAREDNESS`, 9 x the `iAmountPerTurn/Div` path, both accepted by the coordinator; the
validator engineer is teaching the tool the Div path); `verify_yp.py` -> `verify_yp: 0 errors`.

Contents: 1 property, 7 level buildings (Exposed and Unready `MAPCATEGORY_EARTH` only, the five good levels on every
map), 3 space source buildings (one per kind of space city), 30 texts, 11 art rows (1 glyph, 10 icons).

Review `r8-rev-society` (`HZ\content\r8\review\REVIEW_YP.md`): accepted with fixes - finding 8 (Zvezda leak told in
the past tense, sealed by January 2026) and finding 9 (Apollo 13: Aquarius until shortly before re-entry) applied in
`gen_yp.py`, finding 12 (these notes) applied.

Revision 2 (coordinator, 2026-11-14): penalty levels Earth-only; three space source buildings; the size-340 space
city's first 50 turns (section below); the Warden displays as "Civil Warden".

## What I made

| name | Type | range | effect |
|---|---|---|---|
| Preparedness | `PROPERTY_HZ_PREPAREDNESS` | - | city property; iAIWeight +40, AISCALE_CITY, operational range -1000..2500, glyph cell 16 |
| Preparedness (Exposed) | `BUILDING_HZ_PREPAREDNESS_EXPOSED` | <= -900 | EARTH ONLY: -2 happiness, -1 percent of population as happiness (1 per 100 citizens) |
| Preparedness (Unready) | `..._UNREADY` | -899..-400 | EARTH ONLY: -1 happiness |
| Preparedness (Watchful) | `..._WATCHFUL` | 100..299 | +1 health |
| Preparedness (Prepared) | `..._PREPARED` | 300..699 | +1 health, +1 health per 100 citizens, flammability -10 |
| Preparedness (Resilient) | `..._RESILIENT` | 700..1299 | +2 health, +1 per 100 citizens, flammability -20, +2 percent production |
| Preparedness (Steadfast) | `..._STEADFAST` | 1300..2199 | +2 health, +2 per 100 citizens, flammability -30, +3 percent production, -10 percent war weariness |
| Preparedness (Unshakable) | `..._UNSHAKABLE` | >= 2200 | +3 health, +2 per 100 citizens, flammability -40, +5 percent production, -20 percent war weariness |

Space sources (ordinary buildings, `iHurryCostModifier` 10000, cost = `cost_levels_r8.tsv` rule_REG of the
technology's column, `iConquestProb` 66, cost modifiers 1/1/1/1 as round 3):

| name | Type | for | technology (column, era) | cost | effect |
|---|---|---|---|---:|---|
| Lifeboat Moorings | `BUILDING_HZ_LIFEBOAT_MOORINGS` | `MAPCATEGORY_CISLUNAR` | `TECH_WEIGHTLESS_FLIGHT` (x125, Transhuman) | 5455 | Preparedness +1 per 8 citizens a turn, +2 happiness |
| Bulkhead Compartment Grid | `BUILDING_HZ_BULKHEAD_COMPARTMENTS` | `MAPCATEGORY_SOLAR_SYSTEM` | `TECH_ORBITAL_MEGASTRUCTURES` (x127, Transhuman) | 5905 | Preparedness +1 per 8 citizens a turn, +3 health |
| District Air Reserves | `BUILDING_HZ_DISTRICT_AIR_RESERVES` | `MAPCATEGORY_LUNAR`, `_MARTIAN`, `_VENUSIAN`, `_TITANIC` | `TECH_ARTIFICIAL_PHOTOSYNTHESIS` (x123, Transhuman) | 5055 | Preparedness +1 per 8 citizens a turn, +3 health |

Each kind of space city gets exactly one (the categories do not overlap; Jovian left out as round 3 rules; Earth
never). The source is `Div(ATTRIBUTE_POPULATION, 8)` - population-scaled on purpose: a fixed 10 would leave a
340-citizen city 24 points short every turn. Against the drain of one per 10 citizens the building alone gives a
net of about pop/40: rests at +263 (Watchful) at 340, +362 (Prepared) at 450, +165 at 200; thread sources and Civil
Wardens on top let it climb further. Subjects chosen to avoid the live Orbital Debris Sentinel Net (FB8), Radiation
Storm Shelter (FB5), Superconducting Storm Shelter (FB12) and the Bell thread's refuges / space weather (scout page
`bell.md`). Names checked against `names_existing_r8.tsv` and the staged batches: no collision ("Lifeboat" alone
appears nowhere; if CU writes a sea "Lifeboat Station" the names still differ).

No technology, no re-homes, no events (none asked of YP).

## Design decisions

1. **The drain is population / 10 per turn, not 1 per citizen.** The guide fixes the source sizes at 2 / 5 / 10. With
   1 per citizen a 340-citizen space city would need 34 large sources just to break even - impossible with the
   20-odd source buildings of five threads. Population / 10 keeps "a growing city must keep investing" (it is a
   constant drain per citizen, 0.1) and makes a megacity reachable: break-even at 340 = 34 points of sources, about
   two large + four medium + two small. Written as `<Div><AttributeType>ATTRIBUTE_POPULATION</AttributeType><Constant>-10</Constant></Div>`
   in a `PROPERTYSOURCE_CONSTANT` (IntExpr.cpp 190-211 `Div` reader, 522-526 evaluate; C++ division truncates
   toward zero, so size 9 drains 0). Precedent of the same expression: `Modules\Alt_Timelines\Nanopunk\Nanopunk_CIV4BuildingInfos.xml`
   94-97 (Div population by -5; that module is switched off) and, LIVE, the core traits
   (`CIV4TraitInfos.xml` 855-858 and about 20 more - reviewer's finding), so the Div form runs in the player's game
   today; probe P2 still confirms the numbers.
2. **Decay 3 percent** (tourism uses 3, education 4): rest value = 100/3 x (sources - drain), measured 33.9x in the
   simulation; time constant about 33 turns. Slow on purpose: neglect takes many turns to bite, investment takes
   about 25 turns to show. Integer decay is 0 while |value| < 34 (CvPropertySource.cpp 329-335).
3. **Levels are non-overlapping** (one level building at a time, no ReplacementBuildings needed); ranges are
   inclusive on both ends (CvCity.cpp 1538). 0 is in the neutral band -399..99, so an old game (all cities at 0) gets
   no level on the first turn. iMinValue / iMaxValue -2000000 / 2000000 as education.
4. **No map categories on the five good level buildings** - an empty list matches every plot (`CvGameCoreUtils.h ::
   isMapCategory` 389-391), so space cities get them too (unlike all 188 live threshold buildings, facts 2.4). The
   two penalty levels carry `MAPCATEGORY_EARTH` only (coordinator, revision 2): `checkPropertyBuildings` then finds
   `canConstruct` false in a space city and never grants them (CvCity.cpp 1547), whatever the value. **No PrereqTech**
   (always constructable; `checkPropertyBuildings` asks `canConstruct(b, false, false, true, true)` every city turn,
   CvCity.cpp 1520-1554). `iCost -1` = the reader's default (CvBuildingInfo.cpp 2119) = never built by hand
   (CvPlayer.cpp 6810); written out because the validator demands an iCost.
5. **Effects small, two of them scaled to size** so they mean something in a megacity: Exposed's extra
   unhappiness and the health of the upper levels use `iHappinessPercentPerPopulation` / `iHealthPercentPerPopulation`
   (CvBuildingInfo.cpp 2637-2638; summed per city, CvCity.cpp 4799-4800, 21922-21939; negative goes to bad happiness
   through `std::min(0, ...)`, CvCity.cpp 8465). Memory note: a missing point of health costs only one food in a
   megacity, so the health is a token; production percent and war weariness are the real rewards. Flammability is a
   static `<Properties>` entry added / removed with the building (CvCity.cpp 4611-4641) - flammability has no
   bSourceDrain, so a recalculation rebuilds it from exactly these entries (facts 2.2). Guide's "production kept in
   bad times" is read as a small production modifier plus less war weariness - there is no engine field for
   "losses in a disaster"; say if another reading is wanted.
6. **Glyph**: FontButtonIndex 16 = first empty cell of row 12 (facts 2.3). Until the font is patched the glyph prints
   blank; the property still works. Art row `hz_glyph_preparedness`.
7. **iAIWeight +40, AISCALE_CITY, range -1000..2500**: the AI values Preparedness sources on buildings through
   `getPropertySourceValue` (facts 2.3); it does not know what a level does. With bSourceDrain and a weight the AI may
   look for "property control" units; none exist, harmless (facts 2.3).
8. **Old games**: values start at 0 everywhere (saves remap properties, ALLOW_MISSING - facts 2.3); the
   "recalculate modifiers?" answer keeps the value (bSourceDrain). Level changes print no message
   (`checkPropertyBuildings` has no AddDLLMessage), so no popup burst in a 161-city empire.

## Old game, no sources (verify_yp.py simulation, engine arithmetic)

| citizens | drain / turn | turn 1 | turn 10 | turn 50 | rests at | Unready after | Exposed after |
|---:|---:|---:|---:|---:|---:|---|---|
| 10 | 1 | -1 | -10 | -34 | -34 | never | never |
| 40 (Earth) | 4 | -4 | -39 | -116 | -136 | never | never |
| 100 | 10 | -10 | -92 | -277 | -339 | never | never |
| 150 | 15 | -15 | -137 | -410 | -507 | 48 turns | never |
| 200 | 20 | -20 | -181 | -541 | -677 | 29 turns | never |
| 280 | 28 | -28 | -252 | -754 | -948 | 18 turns | 90 turns |
| 340 (space) | 34 | -34 | -305 | -911 | -1151 | 14 turns | 49 turns |
| 450 (capstone) | 45 | -45 | -402 | -1201 | -1522 | 10 turns | 29 turns |

The two right-hand columns are when the VALUE crosses -400 / -900; only an Earth city gets the penalty building
there (revision 2). So a size-40 Earth city never sees a penalty, an Earth city would need more than about 270
citizens (Earth cities run 120-150 late) and 90 turns of neglect to be Exposed, and space cities never get a penalty
building at all.

### The player's size-340 space city in the first 50 turns after the install (revision 2)

Simulated with the engine's arithmetic (`verify_yp.py`, last block of its output). The city starts at 0.

| turn | nothing built | its space source built at once | space source finished on turn 20 |
|---:|---:|---:|---:|
| 1 | -34 | +8 | -34 |
| 5 | -164 | +39 | -164 |
| 10 | -305 | +73 | -305 |
| 15 | -427 | +102, Watchful | -427 |
| 20 | -532 | +127, Watchful | -532 |
| 25 | -621 | +148, Watchful | -420 |
| 30 | -698 | +167, Watchful | -325 |
| 40 | -821 | +197, Watchful | -174 |
| 50 | -911 | +217, Watchful (rests at +263) | -62 (Watchful at about turn 70) |

What the player SEES: a new "Preparedness" row in the city's property table (glyph blank until the font patch) with
a number that falls by 34 the first turn and by less each turn after; the Pedia and the building list show the new
level buildings; nothing else changes - no penalty building, no message, no popup, at any value. If the player
builds the city's space source (Lifeboat Moorings, Bulkhead Compartment Grid or District Air Reserves, 5,055 to
5,905 hammers), the number turns upward that turn, and the first good level (Watchful, +1 health) appears after
about 15 turns. Only the Great Filters and the round's stories read the low number (through Python), so a
neglected space city is worse off when a Filter strikes and in no other way. What sources buy: Earth 40 with 2 small + 1 medium rests at 165 (Watchful); with 2 small + 2
medium + 1 large at 657 (Prepared); space 340 with 2 large + 4 medium + 5 small at 526 (Prepared); Unshakable needs
about 66 points above the drain - the top is meant to be rare.

## Validator

**12 errors, none a fault of the XML:**
* 3 x "unknown identifier PROPERTY_HZ_PREPAREDNESS" (one per space building) - a fixed Type of guide 1.3 that the
  tool does not know yet (allowed by the brief). Every thread author with a source will see it too.
* 9 x "tag path `PropertyManipulators/PropertySource/iAmountPerTurn/Div` (and its `AttributeType` / `Constant`) is not
  used by any live BuildingInfo". True for buildings, but the same `Div` population / `Constant` form is live in the
  core traits (`Assets\XML\Civilizations\CIV4TraitInfos.xml`, e.g. lines 855-858; about 20 uses - found by the
  reviewer), so it runs in the player's game today. The engine reads it exactly like
  the live `Mult` form: `IntExpr::read` (IntExpr.cpp 190-211) builds `IntExprDiv` from the two children through the
  same recursive reader, `IntExprDiv` is an `IntExprOp` like `IntExprMult` (IntExpr.h 88, 132), evaluate guards a
  zero divisor (522-526), and the help line prints "citizen / 8" (`buildOpNameString` 533-536). The property's own
  drain uses the same `Div` (the validator does not read PropertyInfos). Probe P2 proves both in the game; if it
  failed, the fallback is the round-3-proven `Mult` form with every number scaled by 10 (coordinator's call).
  The tools engineer could add the path to the validator's engine-accepted list (`ENGINE_OK`).

**26 warnings - all expected:**
* 7 x shared Civilopedia key (live threshold buildings share one pedia too, e.g. `TXT_KEY_BUILDING_TOURISM_PEDIA`).
* 5 x no MapCategoryTypes (the good levels), 7 x no PrereqTech - intended (decision 4).
* `Horizons_YP_CIV4PropertyInfos.xml`: "file name does not match any known kind" - the TOOL does not know the
  PropertyInfo kind; the engine loads `CIV4PropertyInfos` from GameInfo and modules (`CvXMLLoadUtilitySet.cpp` 796;
  facts 1.1). For the tools engineer (r8-tools-val).
* 6 x property text keys "not referenced" - they are, by the PropertyInfo file the tool does not read.

## Sources of facts in the texts

* Vigiles of Rome set up by Augustus in AD 6, seven cohorts, firefighting and night watch:
  https://en.wikipedia.org/wiki/Vigiles (fetched 2026-11-14).
* Great Fire of London 1666; Rebuilding of London Act passed February 1667 (royal assent 8 February 1667), brick
  and stone preferred: https://en.wikipedia.org/wiki/Rebuilding_of_London_Act_1666 (fetched 2026-11-14). Text says
  "favoured brick and stone over timber" (not "required").
* Sendai Framework for Disaster Risk Reduction 2015-2030, adopted by UN member states in March 2015 at Sendai, Japan,
  endorsed by the UN General Assembly in June 2015: https://en.wikipedia.org/wiki/Sendai_Framework_for_Disaster_Risk_Reduction
  (fetched 2026-11-14). Its four priorities (understanding disaster risk; strengthening governance; investing in risk
  reduction for resilience; enhancing preparedness for response and to "Build Back Better") are the framework's own
  list; text paraphrases first and last.
* Lifeboat Moorings: SOLAS 1914 adopted after the Titanic, prescribed lifeboats and emergency equipment:
  https://en.wikipedia.org/wiki/International_Convention_for_the_Safety_of_Life_at_Sea; Apollo 13 oxygen tank
  explosion 13/14 April 1970, the LM Aquarius used as a "lifeboat": https://en.wikipedia.org/wiki/Apollo_13 (the crew
  returned to Odyssey and cast Aquarius off shortly before re-entry - reviewer's finding 9; text says "until shortly
  before re-entry"); Soyuz
  MS-22 radiator holed by a micrometeoroid, coolant leak 14 December 2022, a seat liner moved to Crew Dragon
  Endurance on 17 January 2023 "to provide lifeboat capabilities", Soyuz MS-23 launched uncrewed on 24 February 2023
  as replacement: https://en.wikipedia.org/wiki/Soyuz_MS-23 (all fetched 2026-11-14).
* Bulkhead Compartment Grid: SOLAS 1974 chapter II-1 covers the subdivision of passenger ships into watertight
  compartments (same SOLAS page); Zvezda air leak since September 2019 through cracks in the PrK transfer tunnel,
  hatch kept closed except when a spacecraft is accessed, and the hatch to the US segment closed while it is open
  (state as of November 2024): https://en.wikipedia.org/wiki/Zvezda_(ISS_module) (fetched 2026-11-14); the cracks
  were sealed and NASA (spokesperson Josh Finch) confirmed the PrK pressure "remains stable" after "additional
  inspections and sealing measures": heise online, 5 January 2026, https://heise.de/-11129028 (citing Ars Technica
  and NASA; fetched 2026-11-14). Text is in the past tense accordingly (reviewer's finding 8).
* District Air Reserves: MOXIE on Perseverance, first oxygen 20 April 2021, 122 g in total, last run August 2023
  (the article gives 3 and 7 August; the text says only "August 2023"):
  https://en.wikipedia.org/wiki/Mars_Oxygen_ISRU_Experiment (fetched 2026-11-14). Oxygen from water ice / carbon
  dioxide on the bodies named is the published ISRU idea, told as the colony's practice, not as a fact of today.
* No quotations used.

## In-game probes wanted (for the bench owner; what to look at)

| id | do | look at / pass if |
|---|---|---|
| P1 | Load the player's save with YP installed (answer the recalculation popup Yes) | game loads; no XML error; `Xml_MissingTypes.log` has no PROPERTY_HZ_PREPAREDNESS / BUILDING_HZ_PREPAREDNESS line |
| P2 | End 1 turn; in a size-40 Earth city and a size-340 space city read `pCity.getProperties().getValueByProperty(iProp)` | -4 and -34 (proves the Div drain, the decay and the city-only object type); a plot / unit / player reads 0 |
| P3 | Same cities, city screen property table and the hover | a "Preparedness" row with the glyph (blank until the font patch) and the value; the change line |
| P4 | Python `pCity.getProperties().setValueByProperty(iProp, 350)`, end a turn | the city gains `Preparedness (Prepared)`: +1 health (+1 per 100 citizens), flammability 10 lower (`getValueByProperty(PROPERTY_FLAMMABILITY)` before / after); set -1000 -> `Exposed` replaces it and unhappiness rises by 2 + pop/100; set 0 -> no level building left |
| P5 | Same in a SPACE city (orbital or Martian) | the GOOD level buildings appear there too (set 350); set -1000 -> NO penalty building appears (Earth only) |
| P5b | In a cislunar, a deep-space and a Martian city: build list | each offers exactly its own space source (Lifeboat Moorings / Bulkhead Compartment Grid / District Air Reserves), an Earth city none; after building it the change line reads +pop/8 - pop/10 (340: +42 - 34) |
| P6 | Save, reload, answer "recalculate modifiers" Yes | the value survives (bSourceDrain 1), the level building is still there, flammability back to the same number |
| P7 | A test building with the 5-per-turn block of `preparedness_block.md` (or the first thread building that has one) | help line "+5 [glyph] per turn"; the city's change is +5 - drain |
| P8 | A Warden in a city (batch YS) | change rises by 2 per Warden |
| P9 | 10 turns of autoplay in the 161-city save | end-turn time unchanged within noise (property solver about 1 percent before); no message spam from level changes |
| P10 | Pedia: open a level building | name, shared pedia text, strategy line, icon |

If P1 or P2 fails, the five thread authors' `USE_PREPAREDNESS` switches go off together with this batch.

## Decided by the coordinator (2026-11-14)

* Revision 2 accepted; `Div` kept (probe P2 decides; the validator engineer allows `iAmountPerTurn/Div`).
* Font row 12 cell 16 is YP's; the glyph is painted in the art phase from `art_YP.tsv`, the tools engineer patches
  the font at install. Domestic Advisor: no change this round. `hzCrescendoPrepared` uses section 4's cut-offs.
* Specialist sources carry `GameObjectType GAMEOBJECT_CITY` (YS's finding, CvCityAI.cpp 744-764 checked by YP);
  block section 2 amended, `verify_yp.py` flags a specialist source without it.

## Open / for the coordinator (superseded where the section above answers)

* The font patch for cell 16 (row 12 of `GameFont.tga` and `GameFont_75.tga`, core files) - whose job?
* The Domestic Advisor's default "Property Watch" page lists the seven live properties by name
  (`CvDomesticAdvisor.py` 1527-1539, facts 2.3); Preparedness only appears in its generic per-property column. A
  one-line Python addition would show it - outside my folder; decide.
* The wrapper `hzCrescendoPrepared` (batch DA) should read `getValueByProperty` and compare with the level cut-offs
  of `preparedness_block.md` section 4 (>= 300 Prepared or better; <= -400 Unready or worse).
* Survey of other batches (last run): one source staged - YS `SPECIALIST_HZ_WARDEN` +2, as the block says. Run
  `verify_yp.py` again later; it lists them and flags amounts other than 2 / 5 / 10 and object types on building
  sources.
* The validator's 9 `Div` tag-path errors (see "Validator"): accept, or teach the tool, or switch to the scaled
  `Mult` form - coordinator's call; I recommend accepting and letting probe P2 decide.
