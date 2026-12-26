# Horizons round 2 - review log

Each reviewer appends its own section. Append, never overwrite.

## Events EE / EL

Adversarial review of batch EE (28 triggers, 82 events) and batch EL (28 triggers, 92 events) against the DLL source
(`CvPlayer::initTriggeredData / canDoEvent / applyEvent / getBestEventTech / getEventCost / canTrigger /
isEventTriggerPossible`, `CvCity::isEventTriggerPossible / canApplyEvent / applyEvent`, `CvPlot::canTrigger /
applyEvent`, `CvPlayerAI::AI_eventValue / AI_chooseEvent`) and the memory note `c2c-event-authoring-gotchas.md`.
All 56 triggers and 174 events checked.

Both batches are generated. Each fix was made in the generator (`EE\_work\gen_ee.py`, `EL\_work\gen_el.py`), and the
files were regenerated. A diff against the pre-review files shows only the lines listed below. The tables in
`notes_EE.md` / `notes_EL.md` were updated to match. `gen_*` self-checks OK, `verify_ee` / `verify_el` all checks
passed.

### Changes made

| file | trigger / event | change | why |
|---|---|---|---|
| EE EventInfos | EVENT_HZ_MILL_TOLL_2 | added `iGold` -100 (`bGameSpeedScale` 1) | "Lower the toll" gave a permanent +1 happy for free, against +1 gold and 2 anger for the other choice. It dominated, so it was not a real choice. Now it costs the lord's lost toll. Choice 1 stays the free fallback. |
| EE TriggerInfos | EVENTTRIGGER_HZ_PLAGUE_SHIP | `BuildingsRequired` Harbor -> Harbor or Port | Port (x35) lists Harbor in its ReplacementBuildings, and a replaced building is disabled (`CvCity::isActiveBuilding`). So every city that built a Port dropped out in the middle of the x32-41 window. No event of this trigger has a building-specific effect, and the text says "port", so an any-of list is safe. |
| EL EventInfos | EVENT_HZ_EL_DUST_BOWL_3 | added `iHealth` 1 | "Let the worst fields go back to grass" was a permanent -2 food with no upside. Choice 2 (gold, with a 50 percent one-off -1 pop) was better in every case. Now choices 1 and 3 are two ways to buy the same +1 health: 1500 gold, or 2 food on the Megafarm. Grass ends the dust storms. |
| EL GameText | TXT_KEY_EVENT_HZ_EL_SCANDALOUS_ALTARPIECE_2 | "Have him paint the beggars out." -> "Have him paint out the drunk and the dockhands." | The popup describes dockhands, washerwomen and a drunk. There are no beggars in it. |

### Checked and found sound (no change)

- **Scope.** All 174 events are city events (`bPickCity`). Building bonuses are used only where the trigger requires
  exactly that building. No `iFood` / `iFoodPercent`, `BuildingExtraHappies` / `BuildingExtraHealths`, or free
  buildings.
- **Replay.** Permanent effects appear only on non-recurring triggers. The five recurring EE triggers carry only
  one-off effects.
- **Gotcha rules.** Every trigger has a choice with no gold, tech, research percent, culture or population cost, so
  the popup always opens and a -1 milestone is always marked fired. Follow-ups are one level deep and each has a
  `LocalInfoText`. `iTechPercent` is at most 15 and only before Transhuman, so it cannot overflow.
- **Placeholders.** In popups `%s1` is the other civ. In world news `%s1` is our civ and `%s4` the other. In
  `OtherPlayerPopup` / `LocalInfoText` `%s1` is our civ. All match `initTriggeredData` and `applyEvent`.
- **Free units.** Each free unit's tech matches the event's `PrereqTech` or the trigger's tech: Stone Axeman / Axe
  Making, Spearman / Copper Working, Crossbowman / Engineering, Trade Caravan / Trade (= Caravan Post), Musketman /
  Flintlock, Fighter x78 before Jet Propulsion x79.
- **`OtherPlayerHasTech`.** It tests the candidate other player (`canTrigger` is called on that player), as the EL
  notes say.

### Judgement calls left for the coordinator (most serious first)

1. **Building bonuses that a replacement wipes out.** When a building is replaced, it is disabled, and a
   `BuildingExtraCommerces` bonus on it stops counting. Three cases are affected:
   - RIVAL_SCRIBES_1 / _3: +1 culture, or +1 research for 50 gold, on the School of Scribes. The Library (x34)
     replaces it one column after the window ends.
   - HEARTH_GOES_OUT_2: +1 culture on the Fire Pit for 20 gold. The Bonfire (x10) replaces it at the same time as the
     choice's own prerequisite, Fire Making (x10).
   - PAINTED_CHAMBER_1: the Fresco Mural (x20) replaces the Cave Paintings.

   The bonuses are short-lived and look permanent. Possible fix: swap them for a plain city effect (culture burst,
   `iHappy`).
2. **HEARTH_GOES_OUT is a pure hazard for most of its life.** Before Fire Making, the only open choice is "1 turn of
   disorder". After Fire Making, most cities soon build a Bonfire and leave the trigger's pool.
3. **The AI always takes the free unit.** `AI_eventValue` values a unit at cost x 2 x HammerCostPercent (no /100),
   which is tens of thousands of points. So the AI always enlists or takes the unit: FLINT_SEAM_3, CARAVAN_WINTERS_3
   (recurring, 80 gold each time), THE_CENSUS_2, TOWN_CHARTER_3, DESERTER_COMPANY_1 (also -1 relations) and
   SOUND_BARRIER_2. This is not really harmful, but it is predictable.
4. **The AI and population loss.** The AI values -1 pop at only -30. In the recurring MINE_COLLAPSE it will "seal the
   gallery" (-1 pop) over 70 gold or 1 turn of disorder almost every time. EL PUMP_HANDLE_3 (-1 pop, nothing else)
   loses to PUMP_HANDLE_1 (+1 health, 2 anger) for humans but is fine for the AI. Consider `iAIValue` on the gold
   choice, or a small benefit for the quarantine.
5. **Nearly dominated "prudent" choices in the boom/bust events.**
   - DOTCOM_BUBBLE_1 (3 anger for certain) against _2: 1500-3500 gold, with a 50 percent chance of 3 anger and 1 turn
     of disorder.
   - BULB_MANIA_2 (2 anger) against _1: 300-800 gold, with a 50 percent chance of 3 anger and 1 turn of disorder.

   Suggest 1 anger for the prudent choice.
6. **BITTER_ROOT_3.** It gives +1 health for 2 certain turns of disorder. _1 gives the same +1 health with only a 30
   percent risk of 1 turn of disorder and 2 anger, so _3 is worse in expectation. Suggest 1 turn of disorder.
7. **Recurring windfalls.**
   - CARAVAN_WINTERS_1 (50-90 gold, no downside, recurring). The text says the caravan "can eat a great deal", but
     there is no food cost; `iFood` is unsafe to use.
   - GREAT_COMET_1 (free festival, recurring).

   Both are acceptable at weights 10 and 6, but they are pure upside.
8. **Sound Barrier.** SOUND_BARRIER_2 gives a UNIT_FIGHTER, a propeller fighter, in a jet / rocket-plane story.
   UNIT_JET_FIGHTER needs Composites, which is far too late. This is cosmetic.
9. **STRANGERS_AT_THE_FIRE** can pick a civ on another continent; the "lost hunters" walked a long way. Adding
   `iOtherPlayerShareBorders` 1 would also make the trigger rarer.
10. **Monotheistic wording in EE medieval texts.** "church", "bishop", "monks ... belong to God", "Since Sunday". EL
    kept religion generic. This is tonal only.
11. **Spelling mixes British and American forms** across the two batches (EE "honor / gray"; EL "colours / licence
    / programme" with "gray / scandalized"). It is not wrong, just inconsistent.
12. **Narrow windows,** as both authors note: WATER_THIEVES x37-42, RIVAL_SCRIBES x28-33, TOURNAMENT x48-51 (once
    per world), PATENT_RACE x65-68, FACTORY_STRIKE x67-71. Many games will not see them.

Validator after the fixes: `hz_validate.py staging\EE staging\EL` gives `ERRORS: 0 WARNINGS: 0`. The whole
`hz_validate.py staging` gives `ERRORS: 0 WARNINGS: 2`. Both warnings are LD leader names that match great persons,
not events.

### Follow-up: coordinator decisions applied

As before, every change was made in `gen_ee.py` / `gen_el.py` and the files were regenerated. The diff against the
previous version shows only these lines. Self-checks OK, `verify_ee` / `verify_el` all checks passed. The trigger
tables in `notes_EE.md` / `notes_EL.md` were updated. Both generators now accept an optional `aivalue` key per choice
(default 1).

| file | trigger / event | change | decision |
|---|---|---|---|
| EE EventInfos + text | HEARTH_GOES_OUT_2 | Removed the Fire Making prerequisite and the +1 culture on the Fire Pit. It is now gold -20 and culture +50. The button is now "Carry a coal from the shaman's ember horn, and make a rite of it." | 1 + 2: no bonus that the Bonfire replacement can wipe out, and a real choice from the first turn (pay and gain culture, or suffer 1 turn of disorder) |
| EE EventInfos | PAINTED_CHAMBER_1 | +1 culture on the Cave Paintings -> `iHappy` 1 (plain city effect), 1 anger kept | 1. The choice must stay culture-free: its two siblings are culture and research percent, so this is the trigger's only free choice. |
| EE EventInfos | RIVAL_SCRIBES_1 | +1 culture on the School of Scribes -> 8 festival turns | 1. Stays the free choice. |
| EE EventInfos | RIVAL_SCRIBES_3 | +1 research on the School of Scribes -> culture +100, gold -50 kept | 1 |
| EE EventInfos | MINE_COLLAPSE_2 (hire diggers, -70 gold) | `iAIValue` 1 -> 400 | 4. The AI used to seal the gallery (-1 pop = -30) every time. Now the gold choice usually wins: about 85 percent at Normal, 75 at Epic, about half at Marathon. |
| EL EventInfos | PUMP_HANDLE_1 (take the handle off) | `iAIValue` 1 -> 50 | 4. A safety margin only. The AI already scored _1 at 0 and the quarantine (_3) at -30 on every speed: +1 health is worth 120 x speed and 2 anger costs 120 x speed (HURRY_ANGER_DIVISOR 10). |
| EE EventInfos | BITTER_ROOT_3 | `iRevoltTurns` 2 -> 1 | 6 |
| EE EventInfos | CARAVAN_WINTERS_1 | added 1 anger (`iHurryAnger` 1) | 7. "They can also eat a great deal": the town resents the drovers eating its winter stores. Anger is a one-off effect, so it is safe on a recurring trigger. |
| EE TriggerInfos | GREAT_COMET | `bRecurring` removed, `iWeight` 6 -> 10 | 7. Now once per game. The weight moved into the 10-20 band the author used for one-time triggers. Choice 1 had to stay free, because _2 costs gold and _3 is research percent. |
| EL EventInfos | BULB_MANIA_2 | `iHurryAnger` 2 -> 1 | 5 |
| EL EventInfos | DOTCOM_BUBBLE_1 | `iHurryAnger` 3 -> 1 | 5 |
| - | free units always taken by the AI | no change | 3: accepted |

Validator after the follow-up: `hz_validate.py staging\EE staging\EL` gives `ERRORS: 0 WARNINGS: 0`. The whole
`hz_validate.py staging` gives `ERRORS: 0 WARNINGS: 2`, the same two LD warnings as before.

## Wonders FW and projects PJ

Scope: FW 36 entries (30 WW, 6 NW; building XML + text), PJ 10 projects (XML + 20 project text keys). Scripts in the
session scratchpad `rfw\` (`probe.py` prerequisite / replacement / envelope dump of the live merged model, `gates.py`,
`show.py`, `envsum.py`). DLL = `HZ\engine\c2c\Sources`.

### Changes made (text only; no XML effect was provably wrong)

| file | key | what was wrong | change |
|---|---|---|---|
| FW GameText | TXT_KEY_BUILDING_HZ_SPACEGUARD_PEDIA | "the United States Congress later made it law": the 1998 one-kilometre goal was a congressional direction to NASA, not a statute (the 2005 Brown Act covered 140 m objects) | "and in 1998 the United States Congress directed NASA to carry it out" |
| FW GameText | TXT_KEY_BUILDING_HZ_FUTURE_CIRCULAR_COLLIDER_PEDIA | "about seven times those of the LHC": true of the old 100 TeV design; the 2025 feasibility study gives about 85 TeV (about six times) | "six to seven times" |
| FW GameText | TXT_KEY_BUILDING_HZ_MUNDANEUM_PEDIA | "from 1910 they gathered it ... into the Mundaneum": the collection moved into the Palais Mondial in 1920; the name Mundaneum came in the mid-1920s | "in 1920 they gathered it ... into the Palais Mondial in Brussels, later named the Mundaneum" |
| FW GameText | TXT_KEY_BUILDING_HZ_EARTH_HERITAGE_REGISTER_STRATEGY | "Every cultural heritage institution in your empire yields extra culture" promises more than the XML: the only `GlobalBuildingExtraCommerces` entry is High-Tech Cultural Enrichment (+3 culture) | "Every High-Tech Cultural Enrichment in your empire yields extra culture" |
| FW GameText | TXT_KEY_BUILDING_HZ_OVERVIEW_INSTITUTE_STRATEGY | "far more patient with long wars" for `iGlobalWarWearinessModifier` -25 (live WWs -10 to -75) | "more patient" |
| FW _work/gen.py | same five strings | the generator would restore the old wording | same five replacements (file now has LF line ends) |

Pedia word counts after the edits: 148 / 151 / 153 (limit 160).

### Checked and found sound (no change)
- **Positional lists, all 36:** every CommerceChanges / CommerceModifiers / YieldChanges / GlobalBuildingExtraCommerces /
  TerrainYieldChanges / GlobalSeaPlotYieldChanges / RiverPlotYieldChanges value is in the slot its Strategy describes
  (Tatlin 0/0/20/10 culture + espionage, Heritage Register 10/0/10 gold + culture, Quantum Internet research + espionage,
  Basic Income -25 gold, Sahara desert food 2 / commerce 1).
- **Scope, read in the DLL:** player-wide `GlobalSeaPlotYieldChanges` (CvPlayer 7580), `iAllCityDefense` (7558),
  `iGlobalWarWearinessModifier` (7518), `iGlobalMaintenanceModifier` (7505), `iGlobalGreatPeopleRateModifier` (7511),
  `BuildingHappinessChanges` (7593); area = own cities on the landmass for `iAreaHealth` / `iAreaHappiness` (7538-7554);
  team-wide `PropertiesAllCities` (CvCity 4626 -> CvTeam::addPropertiesAllCities); city-local `TerrainYieldChanges`
  (CvCity 10749), per-population health / happiness (value x pop / 100). `iGlobalPopulationChange` fires once on
  completion only (CvCity 14457), so C4 Rice losing its rice later does not take population back.
  `CommerceChangeDoubleTimes` counts game YEARS, not turns (CvCity 12066) - same as every live culture wonder.
  `PrereqOrFeature` = owned (or neutral, strict vicinity off) plot in the city radius (CvCity 20291).
  An empty MapCategoryTypes (Post-Scarcity Commons, Memetic Conservatory) is valid everywhere (isMapCategory template).
- **Requirements:** all 48 referenced buildings are live, unlock no later than their wonder, and either never obsolete /
  get replaced or carry their whole chain (Maglev -> Vactrain -> Gravity Train, Wireless -> EMP -> Superconducting,
  Commercial -> International Port -> Ocean Administration, Hospital -> Healthcare Megacomplex, Advanced Floodwall -> Ocean
  Administration, Carbon Exchange -> Ecosystem Services Market). None of their own gates contradicts the wonder's terrain
  or coast gate. Rice trades from Gathering. Ice (300-650 plots) and volcanoes (6-14 per Earth) appear in the v2 map
  proofs (`mapfix\v2\proofs\out_seeds_*.txt`), so Antarctic World Park and Caldera Cooling Wells are reachable.
- **Envelope (live buildable WW/NW, script output):** all values within same-era or all-era live WW/NW ranges:
  Bering trade routes 2 / foreign +50 (Orient Express, Feitoria 50), Spaceguard +25 defence (Nanite Defuser 50), Overview
  -25 WW (live -10..-75), Newton +15 global GP (late 10, all-era 20-50), Broadacre health 20 per pop (regular 25) and
  happiness 10 per pop (WW 20), Manhattan -20 maintenance (Dosan, Matsumoto -25), Transaqua area health 2 (Pont du Gard 2),
  Quantum Internet espionage defence 30 (max 30), Lifelong Learning +25 GP (House of Parliament 25), Caldera +25 production
  (Plymouth Arcology 30), Future Generations RevIdx -10 (Venusian Capitol -10), Climate Corps worker speed 25 (NW 25).
- **Projects (CvTeam::processProjectChange 4510):** happiness, health, maintenance and CommerceModifiers go to every
  player of the completing team; iWorldHealth to every living player; nothing touches victory (no VictoryThresholds, no
  bSpaceship, no PrereqProjects); CvVictoryScreen only lists projects with thresholds. All ten costs = 8 x cost_base of the
  tech column (same rule as all 25 live projects). Bonus speed-ups (Copper Ore, Aluminum Ingots, Fiber Optic Cables) trade
  before their project's tech. Positional CommerceModifiers match the notes (Telegraph gold 5 / espionage 10, Cable gold
  10 / espionage 5, Transit and IGY research 10, Nubian culture 10). Effects are inside the live envelope (Encyclopedia,
  Evolution, Cure for Cancer, Longevity).
- **Text:** all 36 FW pedia entries and 10 project entries fact-checked from my own knowledge; apart from the three fixes
  above every verifiable date, name and figure is right (e.g. Mohole 1961 / 183 m / 3,600 m, Kola 12,262 m, Orca 4,000 t,
  Mammoth 36,000 t, 326 days, Carbis Bay, Groeskamp-Kjellsson 475 / 160 km, Tatlin rotations, World Weather Watch 1963,
  Stormfury 1962-83, Alaska dividend 1982, Rodding 1844, Faure 1972, Madrid Protocol 1991 / review 2048, DART 32 min,
  Prime Meridian 22-1, Pacific Telegraph 24 Oct 1861, Rahima Banu 1975 / Maalin 1977, Abu Simbel 1964-68, IGY 67
  countries, FLAG 1997, SEA-ME-WE 3, MSB 10 percent by 2009).

### Judgement calls left for the coordinator (most serious first)
1. **Two "Spaceguards".** FW `BUILDING_HZ_SPACEGUARD` (WW, Weaponized Gravity Fields x132) and PJ
   `PROJECT_HZ_SPACEGUARD_SURVEY` (team project, Planetary Defenses x119) are the same subject with nearly the same
   Civilopedia (Clarke's Rendezvous with Rama, the Spaceguard Survey, DART shortening Dimorphos' orbit by 32 minutes), and
   the live P2K NW Asteroid Deflection System (x95) already covers asteroid defence. Keep one; re-theme or drop the other
   (the WW's all-city defence fits; the project's nuke interception is the stretch its author admits).
2. **Mohole to the Mantle duplicates Mission to Earth's Core.** FW notes say the Earth's-core idea was dropped because the
   mod has it, but the live WW `BUILDING_MISSION_TO_EARTHS_CORE` (x119) is +10 research, 3 Scientist slots, 1 GS point,
   and the Mohole (x103) is +12 research, 3 Scientist slots, 2 GS points - same concept, same effect set, 16 columns
   earlier. Suggest a different effect for the Mohole (e.g. production / a mining bonus) or drop it.
3. **Garden Earth vs Gaia Memorial Gardens.** Live FB3 NW Gaia Memorial Gardens (Ecosynthesis x132, Earth) gives +3
   happiness and +2 global health; FW Garden Earth (x133) gives +3 happiness, +2 global health and pollution removal.
   Similar name, same idea, same numbers one column apart. Differentiate Garden Earth's effect.
4. **Spaceguard Survey project: nuke interception with no upkeep.** Every live nuke-interception project carries a
   maintenance penalty (AA +5/+5, Laser +5/+5, SDI +10/+10, Railgun +15); this one gives +10 interception plus +1
   happiness free. Team total with all five reaches 85 percent. Add `iGlobalMaintenanceModifier` 5 or drop the
   interception (moot if item 1 drops the project).
5. **The Ocean Cleanup** `GlobalSeaPlotYieldChanges` +1 food is player-wide on every worked water plot (only live user:
   Colossus, +1 commerce, Ancient). Strong for a coastal empire; the AI does not value this tag at all (no
   GlobalSeaPlotYield in CvCityAI), so only the human profits. Author's own doubt; consider 1 food on the city's own
   sea plots instead or accept.
6. **National Citizens' Assembly `iAnarchyModifier` -50** on a NW; the two live NWs use -25 (National Courier System,
   Supreme Court); -50 has only WW precedent (Nara). Suggest -25.
7. **Duplicate stories in text:** Earth Heritage Register's pedia opens with the Abu Simbel rescue, which is the whole
   subject of the PJ Nubian Monuments Campaign project (and the live Abu Simbel WW). The Spaceguard pair (item 1) also.
8. **Future framed as fact:** the last sentences of Broadacre City ("In a world whose heavy work has moved off the
   planet...") and Earth Heritage Register ("For a civilization spread across the Solar System...") speak of the game's
   future in a history text (author-flagged). Acceptable as framing; cut if the pedia rule is read strictly.
9. **Name neighbours:** PJ "Cassini Survey" (French map) next to the live "Cassini-Huygens" building (Saturn probe);
   FW "Rosetta Project" next to the live "Rosetta Stone" WW (which obsoletes at the Rosetta Project's own tech - a nice
   hand-over, but players may confuse them).
10. **Minor:** Broadacre's `iHappinessPercentPerPopulation` is also not valued by the AI (no CvCityAI use); Newton's
    Cenotaph gates only on a University (Medieval) plus pop 13; Antarctic World Park and Roden Crater have no building
    gate at all (terrain only). `PrereqAmountBuildings` counts (Weather Station 3, Cloud Server 4, Animal Preserve 2,
    Megastructure Yards 2) scale with world size (Gigantic x2.6).

Validator after the changes: `python tools\hz_validate.py staging` -> 55 files, 242 buildings (WW 140, NW 20, regular 82),
282 events, 91 triggers, 1778 text keys - `ERRORS: 0   WARNINGS: 2` (both LD leader-name notes).

### Follow-up: coordinator decisions applied (FW / PJ)

FW changes were made in `FW\_work\gen.py` and regenerated (`python gen.py`: no PROBLEMS; `art_requests_FW.tsv` byte-identical
to before). PJ has no generator in staging, so the staged project XML and text were edited directly (the old copies in the
session scratchpad `pj\text_projects.xml` and `pj\val_projects\` are now stale). All Types and art ids are unchanged.
Notes tables updated in `FW\notes_FW.md` and `PJ\notes_PJ.md`.

| item | entry | change |
|---|---|---|
| 1+4 | PJ PROJECT_HZ_SPACEGUARD_SURVEY | `iNukeInterception` 10 removed; `CommerceModifiers` research +10 added (team; +1 happiness and Aluminum Ingots +50 kept). Pedia rewritten about the survey: Clarke's name, Morrison's 1992 workshop, Shoemaker-Levy 9, the 1998 ten-year goal, LINEAR and Catalina, more than nine in ten of the roughly 980 kilometre-sized bodies found by 2011, none known to threaten the Earth in the coming century (155 words). The notes' strategy sentence now mentions the wonder. |
| 1+4 | FW BUILDING_HZ_SPACEGUARD | Effects unchanged. Pedia rewritten about deflection: the kinetic impactor, DART on 26 September 2022 against the 150 m moonlet Dimorphos, the 32-minute orbit change amplified by ejecta recoil, Hera (2024), the Lu-Love gravity tractor; no Clarke and no survey history (159 words). Strategy: "... turning the watch kept by the Spaceguard Survey into a shield." |
| 2 | FW BUILDING_HZ_MOHOLE | Research +12 / 3 Scientist slots / 2 GS points replaced by production +15, `ExtraFreeBonuses` Nickel Ore 1 + Chromite Ore 1 (minerals of mantle peridotite; the live Core Mine grants the same pair), 2 Great Engineer points. Advisor Economy; flavours production 10 / science 2. Strategy rewritten. Envelope: production 15 = Arconic Tower; free bonuses are routine on live WWs. |
| 3 | FW BUILDING_HZ_GARDEN_EARTH | +3 happiness / +2 global health removed. Now +10 gold, +15 culture, tourism +20/turn, and +2 gold +2 culture on every State Park and Rewilderness in the empire (both live, never obsolete or replaced); air and water pollution -100 kept. Flavours culture 8 / gold 6 / growth 4. Strategy rewritten (Earth as a garden that visitors pay to see). |
| 5 | FW BUILDING_HZ_OCEAN_CLEANUP | `GlobalSeaPlotYieldChanges` food +1 (empire-wide, ignored by the AI) -> `PlotYieldChanges` PLOT_OCEAN food +2 on the city's own water plots (CvCity::changePlotYieldChanges, city-local; valued in CvCityAI 6177; live shape from Burj al Arab / Itsukushima / regular PLOT_OCEAN +2 food). Strategy rewritten. |
| 6 | FW BUILDING_HZ_CITIZENS_ASSEMBLY | `iAnarchyModifier` -50 -> -25. Strategy "much less anarchy" -> "less anarchy". |
| 7 | FW BUILDING_HZ_EARTH_HERITAGE_REGISTER | Pedia now opens with the 1965 White House conference's call for a "World Heritage Trust" and adds Dresden's Elbe valley, struck from the list in 2009 after the bridge, as the example of the convention's limits; no Abu Simbel (159 words). |
| 8, 9 | - | left as they are (coordinator). |

**Art that no longer matches its subject (art tables NOT edited, as instructed):**
- `hz_spaceguard_survey` splash shows "a tiny bright spacecraft about to strike" the asteroid - that is now the wonder's
  subject. New subject: *night on a desert mountain top, two large white survey-telescope domes open under the Milky Way;
  in the sky a faint asteroid shown as a short dotted streak of successive positions among the stars, with a thin orbit
  line drawn beside it; no spacecraft.* (The icon still fits.)
- `hz_spaceguard` splash shows survey telescopes, which now belong to the project. Suggested new subject: *a dim mission
  control room whose main screen shows a small boxy spacecraft a moment before striking a grey rubble moonlet beside a
  larger asteroid, with a second screen showing the moonlet's orbit bent inward after the impact.* (The icon - an
  asteroid nudged off course by a spacecraft - still fits.)
- `hz_earth_heritage_register` splash shows Abu Simbel through the windows. Suggested new subject: *the same hall of the
  register, its windows looking out on a panorama of the first listed sites - the black lava coast of the Galapagos with
  a giant tortoise, a Yellowstone geyser and the octagon of Aachen Cathedral.* (The icon's "tiny temple facade" can stay.)
- Mohole, Garden Earth and Ocean Cleanup pictures still fit.

Validator after the follow-up: `python tools\hz_validate.py staging` -> 55 files, 242 buildings (WW 140, NW 20,
regular 82), 282 events, 91 triggers, 1778 text keys - `ERRORS: 0   WARNINGS: 2` (both LD leader-name notes).

## Units UA, leaders LD, names PJ

Reviewer scripts: `C:\Users\jeffr\AppData\Local\Temp\claude\7acef40f1dccca9d\99ec33f0-f481-442c-8b4b-f065fe5a7d13\scratchpad\r2rev\`
(`leaders.py` leader vs clone diff, `traits.py`, `civs.py`, `colors.py`, `units.py`, `blds.py`, `gpdup.py`, `cities.py`).
**Note for the installer:** the round-2 XML of UA / LD / PJ is already copied into `MOD\Assets\Modules\Horizons` (identical to
staging before this review) and the two LD Python patches are already applied. The staged files changed below (PJ zDepend
unit file, LD and UA game-text files) must be copied again.

### Changes made

| file | entry | change and why |
|---|---|---|
| PJ/Modules/Horizons/zDepend_Horizons_PJ_CIV4UnitInfos.xml | all 12 entries | Added `<FormationType>FORMATION_TYPE_DEFAULT</FormationType>`. `CvUnitInfo::read` clears `m_szFormationType` when the tag is absent (`GetOptionalChildXmlValByName(std::string&)` -> `clear()`, CvXMLLoadUtilityGet.cpp:689) and `copyNonDefaults` restores it only when it equals `FORMATION_TYPE_DEFAULT` (CvUnitInfo.cpp:5854), so a names-only merge left all 12 great-person units with an empty formation type. All 12 core entries use FORMATION_TYPE_DEFAULT, so restating it reproduces the core value exactly. (Same latent loss already happens live to UNIT_WORKER / UNIT_GREAT_HUNTER via Megafauna's zDepend file - not ours to fix.) Header comment updated. If `names_build.py` (PJ scratchpad) is re-run, re-add the tag. |
| LD/XML/GameText/Modules/Horizons/Horizons_LD_CIV4GameText.xml and LD/_work/texts_ld.py | TXT_KEY_LEADER_HZ_PUDUHEPA_PEDIA | "she served the goddess Hebat" -> "she served as a priestess of Shaushka, the Hurrian Ishtar". Hattusili III's Apology: he married Puduhepa, daughter of Pentipsharri, priest of Ishtar (Shaushka) of Lawazantiya, at the goddess's command; Hebat is the goddess she honours as queen (Firaktin relief, prayers), which the text keeps. |
| same LD text file + texts_ld.py | TXT_KEY_CIVILIZATION_HZ_POLAND_PEDIA | Anachronism: "as the Polish-Lithuanian Commonwealth ... gave Europe Nicolaus Copernicus" (Copernicus died 1543, the Commonwealth dates from the Union of Lublin, 1569) -> "joined as the Polish-Lithuanian Commonwealth from 1569 ... the kingdom had already given Europe Nicolaus Copernicus". |
| same | TXT_KEY_LEADER_HZ_LADY_SIX_SKY_PEDIA | Dropped "with the titles of a reigning queen": her stelae name her as a Dos Pilas lady acting as regent, and the authors meant to avoid claiming a queenly title (notes_LD.md section 5). |
| same | TXT_KEY_LEADER_HZ_AKBAR_PEDIA | "deep into the Deccan" -> "into the northern Deccan" (Khandesh, Berar, Ahmadnagar; the south was never his). |
| UA/XML/GameText/.../Horizons_UA_CIV4GameText.xml and UA/_work/gen_ua.py | TXT_KEY_UNIT_HZ_BOLT_ACTION_RIFLEMAN_PEDIA | The Dreyse needle gun was itself a bolt action, so "followed by metal cartridges, bolt actions such as the Mauser" was wrong -> "followed by bolt-action rifles firing metal cartridges, such as the Mauser of 1871". |
| same | TXT_KEY_UNIT_HZ_HOUNDSMAN_PEDIA | Shuwaymis engravings "at least eight thousand years old" -> "thought to be some eight thousand years old" (the dating is a tentative estimate). |
| same | TXT_KEY_UNIT_HZ_HYDRAULIC_ENGINEERS_PEDIA | Shu was a Qin commandery, not a province. |
| PJ/gp_names_PJ.tsv (catalogue only, not game text) | Dadabhai Naoroji, Sarah Aaronsohn | "first Asian member" -> "first Indian elected" (Dyce Sombre sat in 1841); "leader of NILI" -> "a leader of". |

Fact-check sources: an independent subagent pass (all texts, 133 city names, 165 names) agreed with the review and supplied the
Poland, Dreyse, Lady Six Sky, Akbar and Naoroji points. Its lower-confidence notes, not applied: Sundiata's capital Niani is
traditional; Ewuare's death date (c.1473 or later) makes "about a decade after his death" uncertain; Benin's trade list
omits the slave trade; Tibetan list uses pinyin Nagqu / Damxung / Yadong (Tibetan forms Nagchu, Damshung, Dromo); Gerrhos
is a Herodotean region, not a town; Sabongida-Ora is a modern Hausa-derived name; Breslau / Stettin / Kolberg already exist
in the Holy Roman list (same places as Wroclaw / Szczecin / Kolobrzeg).

### Checked and found sound (no change)

- **Civilization merge entries (8).** Re-read `SetGlobalClassInfo` (CvXMLLoadUtilitySet.cpp:1576-1637), `CvCivilizationInfo::read`
  / `copyNonDefaults` (CvInfos.cpp:10821-11046), `CvInfoBase::copyNonDefaults` (185-224), `StringArrayExtend`
  (CvXMLLoadUtilityModTools.cpp:40-116), `copyNonDefaultDelayedResolution` (CvGlobals.cpp:2854) and the civ destructor
  (10616-10624). Nothing else on the civilization can be wiped or duplicated: description / short / adjective / pedia keys,
  art define, colour, art styles, sounds, bPlayable / bAIPlayable come from the core entry; FreeBuildings are unioned;
  city names: old list kept first, nothing added (merge has none); FreeTechs / DisableTechs OR-ed; leaders OR-ed;
  DerivativeCiv kept (the old object's delayed-resolution entry is removed in its destructor after being copied, no
  dangling pointer); spawn-rate / StronglyRestricted copied. The InitialCivics trap is real but cannot fire: when the tag is
  present `read` fills every option (InitList default 0, never -1), so the buggy copy loop never runs; all 8 lists equal the
  core (15 options, no module adds a civic option). Load order verified: leaders (837) are sorted (840-844) before
  civilizations are read (848). No `bForceOverwrite`.
- **Leaders (12) vs clone.** Diffed every tag: only Type / Description / Civilopedia / ArtDefineTag / FavoriteCivic /
  FavoriteReligion / Traits / Flavors / music blocks and the personality numbers listed in `gen_ld.py` differ. All changed
  numbers inside the live range (iMaxWarRand 50-400, iWonderConstructRand 0-50, iBuildUnitProb 20-40, victory weights
  0-70). None of the 12 clone sources uses DefaultTraits / DefaultComplexTraits (only Barbarian, Neanderthal, Alexander do),
  so the `Traits` list is what the game assigns. All 12 favourite civics are live, playable civics; religions exist.
- **Traits under every option.** Each base trait and its `1` twin exist in core and in the Thunderbrd Complex-Traits module
  (as `ReplacementID` replacements). `isValidTrait` (CvTraitInfo.cpp:1842-1886): the pairs give 2 positive + 1 negative
  with or without Developing Leaders; negatives drop under No Negative Traits. Under Complex Traits, Revolutionary
  (Ewuare) is a positive trait (bNegativeTrait 0) - same for the live Washington, Willem, Cetshwayo, Lenin, Nebuchadrezzar.
  Fanatical's complex replacement carries `OnGameOptions COMPLEX_TRAITS` - affects only that replacement; live precedent.
- **New civilizations vs template** (Mongol, China, Russia, Mali): same tag set; differences only the intended ones
  (colour, culture region, art style for Poland, no DerivativeCiv for Scythia). Cultures-module gates verified:
  Scythian (C_AC_MIDDLE_EASTERN or EUROPEAN), Tibetan (ASIAN), Polish (EUROPEAN), Benin (AFRICAN).
- **Python.** Searched all of `Assets\Python` for tables keyed by civilization / leader strings or indices: only
  CvCultureLinkInterface (patched, guarded, indentation checked in the live file), DynamicCivNames (femaleLeaders only;
  unguarded `getInfoTypeForString` gives -1 harmlessly if the module is removed), RandomNameUtils (has_key fallback),
  RebelTypes (pre-filled list per civ; HZ civs sort between H and I, so the pre-existing `RebelTypeList[-1]` quirk for absent
  civs still lands on the last civ, unchanged), RevDefs (barbarian only), CvEventManager (Neanderthal string compare),
  CvDiplomacy.filterUserResponse (generic responses pass when no civ/leader filter is set). Map scripts: only WBSave
  scenarios name civs (by string, ignored if absent). Nothing else can raise.
- **Units (16).** Every clone difference matches notes_UA.md (diff_out.txt re-checked against live XML; module
  re-declarations considered - only UNIT_WORKER has one (Megafauna upgrade), irrelevant to the engineers). Gating
  bonuses trade by the unit's tech (BONUS_DOG and COPPER_WARES at the unit's own tech). Upgrade targets all live and later;
  no live unit upgrades into a UA unit. Building gates: Shipwright, Commercial Airport, Elephant Trainer never obsolete;
  Healers Hut / Hospital lists include their replacements; Dujiangyan has no ObsoleteTech. Free Guerilla I+II on Mountain
  Infantry: `CvUnit::isPromotionValid` returns true for the unit's own free promotions (CvUnit.cpp:19657-19661); GUN is a
  prerequisite combat of the line anyway; the two stack (+50 percent hills / peak defence). TrainCondition on Networked
  Infantry is honoured by `CvCity::canTrain` (CvCity.cpp:1997) and has 96 live uses. bInvestigate matches UNIT_AGENT.
  Help texts match the XML (Tower Elephant +50 vs mounted and wooden siege, no defensive bonus; rifleman +25 vs mounted).
- **Great-person names.** `CvUnitInfo::copyNonDefaults` appends module UniqueNames after the core list
  (CvUnitInfo.cpp:5856-5868, old first, exact duplicates dropped). Default-mismatch audit of the merge for the fields the
  12 GP units use: iCost -1, iAdvancedStartCost / iCombatLimit / iMaxHP / iAggression / instance limits all default in
  core, so nothing else is reset (FormationType was the one loss, fixed above). Loaded live precedent: Megafauna's
  zDepend re-declares 35 core units (incl. UNIT_GREAT_HUNTER) the same way. All 165 names read: real, dead, profession fits,
  dates right to the precision given. Fuzzy duplicate search against all live GP / unit / leader names: no duplicate.
- **History.** All 12 leader and 4 civilization pedias and the 16 unit pedias read against known sources: no other error
  found (Ur-Nammu chronology, Kurukan Fuga, Breitenfeld / Lutzen, Todar Mal, Hormuz 1622, Naranjo 682 / 693 / 741, Golden Law
  13 May 1888, Spargapises, Songtsen Gampo's queens and Jokhang, Statutes of Wislica / Piotrkow, Ewuare's 201 towns,
  Gokstad replica 1893, Belitung wreck, Babington plot, Berlin Airlift 2.3 million tons ...). Tone neutral.

### Judgement calls left for the coordinator (most serious first)

1. **Installed copy is stale.** See the note at the top of this section: reinstall the PJ zDepend file and the LD and UA
   text files.
   Leader portraits, civilization flags and UA / LD buttons are not in `Assets\art` yet (art step pending); until they are,
   the leader screen and the new units show missing art.
2. **Scythia's colour** (0.80 0.58 0.16 gold) is the closest of the four to a live civilization: distance 0.15 to Brazil's
   dark goldenrod (0.72 0.53 0.04), 0.17 to Tibet's saffron. Secondary colours differ (cyan vs Brazil's dark blue). Live
   civs share identical primaries too (Denmark / Japan), and duplicates are re-assigned at game start, so acceptable; a
   more distinct gold or a turquoise primary would read better on the map.
3. **Mountain Infantry** (x74) is weaker (32 vs 34) and dearer (1000 vs 990) than Infantry one column earlier; it only
   wins on hills / peaks (+50 percent). Intended as a specialist; the AI's city-defence choice may rarely pick it outside
   hill cities.
4. **Bolt-Action Rifleman art** keeps the hero define's `bActAsRanged 0`; every live rifle infantry define (Rifleman,
   Infantry, and the UA Mountain Infantry) uses 1, so this one will charge into melee animations. Cosmetic; set to 1 if
   the hero model's animations allow (infantry.kfm does).
5. **Air Freighter** 24 moves + all-terrain (the authors' item 1): by the Atomic era railways already move Freight far;
   leave unless playtests show instant delivery is too strong.
6. **Scythian city list** mixes settlements with kurgans (Chertomlyk, Solokha, Kul-Oba, Tovsta Mohyla, Kelermes,
   Kostromskaya, Arzhan, Pazyryk, Issyk ...) and Russian / Ukrainian transliterations; "Neapolis" is also a Roman city
   (the second civ to found it just takes another name). Benin's list includes Yoruba / Igbo towns under Benin influence
   (Owo, Akure, Onitsha, Eko). Polish city names will coexist with German-form names (Danzig / Gdansk) in mixed games.
   All cosmetic.
7. **Religion picks:** Tomyris -> Tengriism and Sundiata -> Islam are the nearest available fits, not historical
   (Scythian religion; Sundiata's largely traditional faith). "Hayreddin Barbarossa" (Great Admiral name) is also the live
   hero unit "Barbarossa" - same person, precedent Zheng He (GP name and hero).

Validator after the changes: `python tools\hz_validate.py staging` -> `ERRORS: 0   WARNINGS: 2` (the two LD leader-name
notes).

### Coordinator follow-up (2026-11-11)

| file | entry | change and why |
|---|---|---|
| LD/XML/GameText/.../Horizons_LD_CIV4GameText.xml | TXT_KEY_CITY_NAME_HZ_SCYTHIA_NEAPOLIS | display name "Neapolis" -> "Scythian Neapolis": the plain name is already a Roman city name (Naples) in the core list. Key unchanged; `_work/gen_ld.py` not regenerated (its list still says Neapolis). |
