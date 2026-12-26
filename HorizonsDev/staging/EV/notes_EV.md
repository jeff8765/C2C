# Horizons batch EV - space-age random events: notes for the reviewer

35 triggers, 108 events (101 button choices + 7 chance follow-ups), 185 text keys, 35 picture briefs. Pure XML, no Python hook
anywhere. Validator: clean (see the end).

## Files

| file | content |
|---|---|
| `Modules\Horizons\Horizons_EV_CIV4EventTriggerInfos.xml` | 35 triggers: A = 12 Sol Chronicle milestones, B = 17 off-Earth hazards / windfalls / dilemmas, C = 6 wonder tie-ins |
| `Modules\Horizons\Horizons_EV_CIV4EventInfos.xml` | their 108 events |
| `XML\GameText\Modules\Horizons\Horizons_EV_CIV4GameText.xml` | 185 keys (English only) |
| `event_art.tsv` | `id <TAB> trigger Type <TAB> picture brief`, one line per trigger, same order as the trigger file |
| `_work\gen_ev.py` | **single source of truth**: all three XML files and the tsv are generated from the data block in this script. To change a number or a sentence, edit it there and run `python gen_ev.py` (it refuses to finish quietly if a batch rule is broken; `--table` prints the table below). Do not hand-edit the XML. |
| `_work\verify_out.py` | independent post-emit check: parses the three generated files and re-derives every rule in this note against the live mod XML (not against the validator cache) |
| `_work\dll_tags.py`, `_work\dll_event_function_diff.txt` | evidence for the DLL statements below |

Integration needs nothing unusual: the two info files go to `Assets\Modules\Horizons\`, the text file to
`Assets\XML\GameText\Modules\Horizons\`, the pictures to `Assets\Art\Event_Images\Horizons\<id>.dds` (35 files, ids in
`event_art.tsv`), and `Horizons` must be listed with `bLoad` 1 in the MLF file. A fresh game is required (the per-game
"active" flag of every trigger is rolled at game start).

## Trigger table

| Type | Sec | Gate (BuildingsRequired, any of) | iWeight | Recurring | Choices | Summary |
|---|---|---|---|---|---|---|
| EVENTTRIGGER_HZ_FIRST_CISLUNAR_HABITAT | A | SPACE_COLONY_CISLUNAR | -1 | no | 3 | first cislunar colony core: culture burst and festival / +40 research on the core / gold |
| EVENTTRIGGER_HZ_FIRST_LUNAR_BASE | A | SPACE_COLONY_LUNAR_BASE | -1 | no | 3 | first lunar base core: +1 population / 3 free scientists / gold |
| EVENTTRIGGER_HZ_FIRST_MARS_COLONY | A | SPACE_COLONY_MARTIAN | -1 | no | 3 | first Mars colony core: culture burst and festival / +2 health in the colony / +50 research on the core |
| EVENTTRIGGER_HZ_FIRST_VENUS_COLONY | A | SPACE_COLONY_VENUS | -1 | no | 3 | first Venus colony core: +15 culture on the core / 3 free engineers / gold |
| EVENTTRIGGER_HZ_FIRST_DEEP_SPACE_COLONY | A | SPACE_COLONY_DEEP_SPACE | -1 | no | 3 | first deep-space colony core: gold / +30 production on the core / +1 population and festival |
| EVENTTRIGGER_HZ_FIRST_TITAN_COLONY | A | SPACE_COLONY_TITAN_BASE | -1 | no | 3 | first Titan base core: culture burst and festival / +60 research on the core / gold |
| EVENTTRIGGER_HZ_FIRST_JUPITER_FACILITY | A | FB5_GALILEAN_TRANSIT_RING, FB5_GREAT_RED_SPOT_OBSERVATORY, ... (9 buildings) | -1 | no | 3 | first Jupiter-system building (FB5 or P2K moon base): 4 free scientists / gold / culture burst and festival |
| EVENTTRIGGER_HZ_FIRST_TERRAFORMED_WORLD | A | TERRAFORMED_MARS, TERRAFORMED_VENUS, ... (13 buildings) | -1 | no | 3 | first terraformed rocky world or moon (13 World Wonders): big culture burst / +2 population / gold |
| EVENTTRIGGER_HZ_FIRST_SWARM_COLLECTOR | A | SWARM_COLLECTOR | -1 | no | 3 | first Swarm Collector Station: +200 research on that collector / gold / culture burst and festival |
| EVENTTRIGGER_HZ_SOLAR_DYSON_SPHERE | A | SOLAR_DYSON_SPHERE | -1 | no | 3 | Solar Dyson Sphere wonder: Golden Age / +1500 research on the Sphere / large culture burst |
| EVENTTRIGGER_HZ_MATRIOSHKA_BRAIN | A | SOLAR_MATRIOSHKA_BRAIN | -1 | no | 3 | Solar Matrioshka Brain wonder: +2500 research on the Brain / large culture burst / 3 great scientists |
| EVENTTRIGGER_HZ_DYSON_SWARM_COORDINATOR | A | DYSON_SWARM_COORDINATOR | -1 | no | 3 | Dyson Swarm Coordinator (the victory building; an epilogue): Golden Age / huge culture burst / gold |
| EVENTTRIGGER_HZ_SOLAR_STORM | B | SPACE_COLONY_CISLUNAR, SPACE_COLONY_LUNAR_BASE | 75 | yes | 3 (+1 follow-up) | shelter (1 turn disorder) / gamble on the forecast (40%: 3 turns disorder + anger) / magnetic shields (needs Shielding; safe) |
| EVENTTRIGGER_HZ_MICROMETEOROID_BREACH | B | SPACE_COLONY_CISLUNAR, SPACE_COLONY_DEEP_SPACE | 60 | yes | 3 | seal the doors (-1 population) / costly instant repair (gold) / evacuate and mend (2 turns disorder) |
| EVENTTRIGGER_HZ_HYDROPONICS_BLIGHT | B | LUNAR_HYDROPONICS_FARM, MARTIAN_HYDROPONICS_ARRAY, ... (7 buildings) | 60 | yes | 3 (+1 follow-up) | burn and ration (1 turn disorder + anger) / import food (gold) / untested strain (45%: 3 turns disorder + anger) |
| EVENTTRIGGER_HZ_REGOLITH_DUST | B | LUNAR_ROCK_QUARRY, FB4_REGOLITH_SINTER_WORKS | 200 | no | 3 | one-time: dust clinic (gold, +2 health) / send the sick home (-1 population) / carry on (-1 health) |
| EVENTTRIGGER_HZ_MARSQUAKE | B | SPACE_COLONY_MARTIAN; obsolete at TECH_STELLAR_ENGINE | 50 | yes | 3 | geology first (+6% research, 1 turn disorder) / ore claims (gold, 1 turn disorder) / mend the domes (festival) |
| EVENTTRIGGER_HZ_PLUME_SAMPLES | B | FB5_EUROPA_OCEAN_DRILL, EUROPA_COLONY, ENCELADUS_RESUPPLY_BASE | 200 | no | 3 | one-time windfall: publish (culture, festival) / found an institute (3 free scientists) / license it (gold) |
| EVENTTRIGGER_HZ_HELIUM3_SPIKE | B | LUNAR_HE3_EXTRACTION_FACILITY, FB5_HELIUM_THREE_SCOOP, ... (4 buildings); obsolete at TECH_ASTROENGINEERING | 50 | yes | 3 | sell at the peak (risky gold) / long contracts (sure gold) / keep the fuel (+5% research) |
| EVENTTRIGGER_HZ_SPACEBORN_CHARTER | B | SPACE_COLONY_CISLUNAR, SPACE_COLONY_LUNAR_BASE, ... (6 buildings); city pop >= 20 | 200 | no | 3 | one-time, colony of size 20+: grant (gold; +2 happy, culture) / assembly seats (festival) / refuse (gold; anger, disorder) |
| EVENTTRIGGER_HZ_LOW_GRAVITY_GAMES | B | CISLUNAR_SPORTS_ARENA, FB6_ZERO_G_GAMES_ARENA, FB10_FREE_FALL_OLYMPIAD | 45 | yes | 3 | underwrite the tournament (gold; culture, festival) / sell broadcast rights (gold) / leave it to the clubs (short festival) |
| EVENTTRIGGER_HZ_COMET_CAPTURE | B | FB4_CISLUNAR_MAGSAIL_TUGS, FB11_PULSE_TUG_DEPOT, ... (5 buildings) | 40 | yes | 3 (+1 follow-up) | attempt the capture (gold; 70%: +2 population, festival) / send cameras (small gold; culture) / let it pass |
| EVENTTRIGGER_HZ_HABITAT_AI | B | CISLUNAR_CONTROL_SYSTEM, DEEP_SPACE_CONSCIOUS_STATION, FB12_STATION_COGNITION_CLUSTER | 45 | yes | 3 (+1 follow-up) | restore from backup (1 turn disorder) / let it think (culture; 40%: 3 turns disorder + anger) / hire auditors (gold; festival) |
| EVENTTRIGGER_HZ_TETHER_RESONANCE | B | SPACE_ELEVATOR, SKYHOOK, ... (6 buildings) | 40 | yes | 3 (+1 follow-up) | halt the climbers (1 turn disorder) / fit dampers (gold) / keep cargo moving (gold; 35%: 3 turns disorder + anger) |
| EVENTTRIGGER_HZ_DEBRIS_CASCADE | B | CISLUNAR_DOCKING_BAY, CISLUNAR_SPACEPORT, ... (4 buildings) | 50 | yes | 3 | close the lanes (2 turns disorder) / fund sweepers (gold) / ion beams (needs Ion Beams; small gold) |
| EVENTTRIGGER_HZ_ASTEROID_GLUT | B | CISLUNAR_ASTEROID_MINE, MARTIAN_ASTEROID_MINE, ... (6 buildings) | 45 | yes | 3 (+1 follow-up) | sell it all (gold; 35%: disorder + anger) / stockpile (smaller sure gold) / give it to the builders (+1 population, festival) |
| EVENTTRIGGER_HZ_VENUS_STORM | B | SPACE_COLONY_VENUS | 50 | yes | 3 (+1 follow-up) | climb above it (1 turn disorder) / reinforce the envelope (gold) / harvest the wind (gold; 35%: 3 turns disorder + anger) |
| EVENTTRIGGER_HZ_TITAN_MONSOON | B | SPACE_COLONY_TITAN_BASE | 45 | yes | 3 | wait it out (1 turn disorder) / raise the pads (gold) / pump the flood into the tanks (gold gain, 2 turns disorder) |
| EVENTTRIGGER_HZ_JOVIAN_RADIATION | B | FB5_GALILEAN_TRANSIT_RING, FB5_IO_SULFUR_WORKS, ... (7 buildings) | 45 | yes | 3 | take cover (1 turn disorder) / move clear of the belts (gold) / shields and tethers (needs Nanoshielding; gold gain) |
| EVENTTRIGGER_HZ_NOBEL_LAUREATE | C | HZ_NOBEL_FOUNDATION; obsolete at TECH_STELLAR_ENGINE | 10 | yes | 3 | laboratory for the laureate (+5% research) / national banquet (culture, festival) / commemorative medal (gold) |
| EVENTTRIGGER_HZ_TOUR_STAGE | C | HZ_TOUR_DE_FRANCE | 10 | yes | 2 | holiday for the finish (festival, culture) / sell the story abroad (gold) |
| EVENTTRIGGER_HZ_GEYSER_SEASON | C | HZ_YELLOWSTONE | 10 | yes | 2 | build lodges (gold) / keep the park wild (culture, festival) |
| EVENTTRIGGER_HZ_CELEBRATED_EDITION | C | HZ_GUTENBERGS_PRESS | 10 | yes | 2 | a copy for every library (culture, festival) / sell to the highest bidders (gold) |
| EVENTTRIGGER_HZ_FAMOUS_LECTURE | C | HZ_ROYAL_SOCIETY; obsolete at TECH_STELLAR_ENGINE | 10 | yes | 3 | print and circulate it (+5% research) / repeat it for the public (culture, festival) / sell seats (gold) |
| EVENTTRIGGER_HZ_THREE_STARS | C | HZ_GUIDE_MICHELIN | 10 | yes | 2 | state dinner for the chef (culture, festival) / promote the city to travelers (gold) |

## Design decisions

1. **Every trigger picks a city** (`bPickCity` 1 on the trigger and on all 108 events) and is gated only by
   `BuildingsRequired` + `iNumBuildings` 1 - no tech prerequisites are needed because the buildings carry them.
   `bShowPlot` is 0 everywhere as instructed; the popup still offers the engine's "Examine City" button.
2. **A - milestones**: `iWeight` -1, not recurring, no `bGlobal`, so each player (AI included) gets each beat once, and
   everybody who has met them reads the one-line world news. All three choices are free and positive; kinds are varied
   across the set (culture burst + festival, gold, permanent research / production / culture on the colony core, free
   specialists, +1 or +2 population, +2 health, Golden Age). **Golden Age appears twice only**: Solar Dyson Sphere and
   Dyson Swarm Coordinator. A 12th milestone was added to fill the long gap between the Jupiter system (x119) and the
   swarm (x133): the first terraformed rocky world or moon (13 existing World Wonders, x125-127; the four gas-giant
   "terraformings" are left out because the text talks about open sky, mud and rain).
3. **B - recurring hazards use only transient effects** (gold, disorder turns, anger, festival turns, culture burst,
   population, research percent). **Permanent effects sit only on one-time triggers** (all of A, plus Regolith Dust,
   Plume Samples, Spaceborn Charter). Reason: the engine remembers each event only once per city, so when the game
   recalculates modifiers a permanent bonus earned twice from a recurring event would come back only once.
4. **Every trigger has a choice with no condition at all** - no gold cost, no tech, no research percent, no culture, no
   population loss - so the popup can always open. (Culture is excluded on purpose, see DLL fact 6.)
5. **Hazard shape**: a free but painful option (city disorder for 1-2 turns), a gold option, and either a gamble
   (`AdditionalEvents`, 35-45 percent for something worse, announced to the owner through `LocalInfoText`) or an option
   that needs a later technology and makes the hazard harmless (Shielding for solar storms, Ion Beams for debris,
   Nanoshielding at Jupiter). The tech options are deliberately several columns after the hazard first appears.
   Follow-ups never cost gold, need a tech or remove population, so a rolled follow-up always applies.
6. **Weights**: recurring hazards 40-75, the three one-time B events 200 (so that they actually happen within roughly a
   hundred turns of becoming possible), wonder tie-ins 10 (the core Las Vegas / Monte Carlo tie-ins use 10, Disneyland 6).
   The engine rolls at most one random event per player in about ten turns in these eras, so higher weights only change
   the share of that one roll, never the total number of popups. `bProbabilityBuildingMultiply` is not used.
7. **Magnitudes.** Reference points: the latest core events (V_GER, Atomic: -14,000 / -8,000 gold for +10 / +5 research
   on a building; DINO_ATTACK on a Stellar-era building: -600 to -3,600; LABORATORY: 35 percent of a tech) and the space
   buildings themselves (FutureBuildings: 3,000-15,000 hammers for +10 to +120 commerce; P2K: several hundred to a few
   thousand gold or research per building; lunar core -1,000 gold per turn). Rule of thumb used: **one "unit" of event
   gold is about the price of one contemporary building** - Nanotech-era events 5,000-12,000, Transhuman 7,000-20,000,
   Stellar milestones 40,000-150,000 - all with `bGameSpeedScale` 1. Permanent building bonuses are a small fraction of
   the building (+40..60 research on a colony core that gives 120-150; +200 on a 2,000 collector; +1,500 on the 25,000
   Sphere; +2,500 on the 50,000 Brain).
8. **No aliens, no FTL, no other stars.** The plume event says in so many words that what was found "is not alive".

## DLL facts this batch relies on (all read in the source and checked against the INSTALLED Sep 2024 DLL)

The research report was written from GitHub master. I compared every event function with the source as of the installed
DLL's date: `doEvents`, `getEventTriggerWeight`, `isEventTriggerPossible`, `canDoEvent`, `applyEvent`, `getEventCost`,
`getBestEventTech`, `CvCity::applyEvent` / `canApplyEvent` / `isEventTriggerPossible`, `CvEventInfo::read`, the help text
and the popup launcher are **identical**; and every tag name the two files use is present as a string in the installed
`CvGameCoreDLL.dll` (`_work\dll_event_function_diff.txt`).

1. **Correction to the research report**: with `bPickCity` 1 on the event, `BuildingExtraYields` and
   `BuildingExtraCommerces` change that building **in the picked city only** and add up correctly. (Without `bPickCity`
   they go to every city.) So "+40 research on the colony core" really is a local bonus.
2. `BuildingExtraHappies` / `BuildingExtraHealths` on a city event do not add: the DLL *sets* the value for **every**
   building in the city, wiping what earlier events gave. **Not used**; plain `iHappy` / `iHealth` (city-local,
   permanent) are used instead.
3. `iFood` / `iFoodPercent` are re-applied every time the game recalculates modifiers (the one effect in the city code
   without the "replay" guard). **Not used** - the blight event costs disorder and anger instead of food.
4. `iHappyTurns` N is +1 happiness (define TEMP_HAPPY) for N turns; it is independent of `iHappy`, which is permanent.
   `iHurryAnger` N is N units of whip-style anger, each lasting 10 turns times game speed.
5. **`iTechPercent` can overflow on the victory tech.** The DLL computes `research cost * percent` in 32-bit integers.
   `TECH_KARDASHEV_ASCENSION` (iCost 6,000,000) costs 180 million beakers at Normal speed and 1.8 billion at Eternity, so
   any percentage above 11 at Normal - above 1 at Eternity - wraps around and can even come out negative. Every other
   enabled tech is at least 30 times cheaper and safe up to about 38 percent. Therefore: (a) no milestone uses
   `iTechPercent` (their "science" choice is a permanent bonus instead); (b) the four triggers that do offer it
   (Marsquake, Helium-3 Spike, Nobel Laureate, Famous Lecture; 5-6 percent) carry `ObsoleteTechs` with a tech that is a
   mandatory prerequisite of Kardashev Ascension (`TECH_STELLAR_ENGINE`, or `TECH_ASTROENGINEERING` for helium-3, where
   the swarm makes fusion fuel old news anyway), so they can never fire while that tech is being researched.
   **Side finding, outside this batch**: core `EVENT_LABORATORY_1` (35 percent of the current research, recurring) and the
   other core percent events have no such guard and will misbehave during the final tech.
6. A choice with positive `iCulture` is unavailable in a city whose stored culture is at the 32-bit ceiling (about 21
   million, which is exactly the top culture level on Eternity). Hence rule 4 above.
7. `iRandomGold` does nothing unless `iGold` is non-zero and of the same sign; the generator enforces this.
8. The installed DLL's AI evaluation follows `AdditionalEvents` recursively **without a cycle guard** (master added
   one). All chains here are one level deep and follow-ups have no follow-ups of their own; keep it that way.
9. A trigger is marked "fired" only when a choice is applied; a -1 trigger whose choices were all unavailable would fire
   again every turn. Rule 4 makes that impossible here.
10. The AI gives no value to `iTechPercent` without `TechFlavors` and values gold at face value, so AI players will
    mostly take the gold choice and sit out hazards in the shelters. Harmless, but do not expect clever AI play.

## Things I am not sure about - please look at these

* **Gold calibration is a judgment**, not a measurement: nobody could look at a real late-game treasury. If a play test
  shows the sums are trivial or crushing, scale all gold in `gen_ev.py` by one factor.
* **Speed scaling is uneven by engine design**: gold and anger scale with game speed, but disorder turns, festival
  turns and city culture bursts do not. On Marathon and slower the free "take a turn of disorder" options are therefore
  relatively cheaper than the gold options, and culture / festival choices relatively weaker, than at Normal. Culture
  bursts were sized generously (3,000-6,000 for a new colony) so that they still register on slow speeds.
* **Frequency** was estimated against a late-game core pool of roughly 1,500 weight (202 recurring core triggers are
  still possible in the Nanotech era, base weights summing to 3,661, many of them gated by terrain or routes). On that
  estimate a player with colonies everywhere sees a space event about every 30 turns and each single hazard about once
  in 300-550 turns (so at Normal speed a given hazard appears in well under half of all games, at Marathon in most).
  If that feels thin or thick in play, multiply the B weights; the total number of popups cannot rise above the
  engine's one roll in ten turns.
* **Dyson Swarm Coordinator** is the victory building (`VictoryThreshold` 1), so its milestone popup arrives together
  with the victory screen and its rewards only matter if the player plays on (or when the Mastery victory is enabled,
  in which case the swarm victory does not end the game). It is written as an epilogue; drop the trigger if you would
  rather not have a popup at that moment. I could not verify in which order the popup and the victory screen appear.
* **Captured colonies**: a player who conquers somebody else's cislunar city gets "our first permanent habitat" for it.
  Rare, and the text still reads acceptably.
* **Jupiter gating**: the first-facility milestone and the radiation event list FB5 buildings whose `PrereqOrTerrain`
  also names `TERRAIN_LAVA_OCEAN` / `TERRAIN_SUBSURFACE_OCEAN`. The C2C_Sol map never places those terrains, so on that
  map the lists are Jupiter-only; on another space map they might not be.
* **`%s5_building`** (name of the required building found in the city) is used in five popup texts. The core uses it in
  two texts, so it works, but it is the least-travelled placeholder here. Triggers whose building list contains a name
  beginning with "The" (Free-Fall Olympiad, Grand Skyhook Terminus) do not use it.
* **Tie-in wonders**: the six `BUILDING_HZ_*` Types resolve against staging HI / HR / HT today; if a wonder is renamed
  or dropped, its trigger here must follow. Gutenberg's Press goes obsolete at Rapid Prototyping, which also ends its
  event; the other five never go obsolete.
* **Missing pictures**: I do not know what the popup does when the DDS named in `EventArt` is absent, so please make sure
  all 35 exist before the module is switched on (or blank the tag for any that are not painted).
* The validator forbids happiness or culture effects on events without `bPickCity`, so "the whole empire celebrates" is
  expressed as a festival in the colony itself. That is a limit of the rules, not an oversight.

## Suggested smoke test

Fire each trigger once from the mod's debug event screen (or WorldBuilder) with a human player: check that the popup
shows picture, text with the city name, two or three buttons with sensible hover help ("35 percent chance for ..." on
the gambles), and that the grey button of a tech-gated choice says which tech it needs. Then found a cislunar city in a
late start and confirm the first milestone appears on the following turn and never again.

## Validator

```
python S\tools\hz_validate.py S\staging\EV
  ERROR x6: unknown building BUILDING_HZ_{NOBEL_FOUNDATION, TOUR_DE_FRANCE, YELLOWSTONE, GUTENBERGS_PRESS, ROYAL_SOCIETY, GUIDE_MICHELIN}
  files: 3  (EventInfo x1, EventTriggerInfo x1, TEXT x1)
  new buildings: 0 (WW 0, NW 0, regular 0); events: 108; triggers: 35; text keys: 185
  ERRORS: 6   WARNINGS: 0          <- exactly the six expected cross-batch references

python S\tools\hz_validate.py S\staging\EV S\staging\HI S\staging\HR S\staging\HT
  files: 9  (BuildingInfo x3, EventInfo x1, EventTriggerInfo x1, TEXT x4)
  new buildings: 56 (WW 45, NW 0, regular 11); events: 108; triggers: 35; text keys: 353
  ERRORS: 0   WARNINGS: 0

python S\staging\EV\_work\verify_out.py
  live reference: 944 techs, 5468 buildings, 39 specialists
  triggers 35, events 108 (choices 101, follow-ups 7), text keys 185, art rows 35
  verify_out: all checks passed
```
