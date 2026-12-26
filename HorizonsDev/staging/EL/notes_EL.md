# Horizons batch EL - random events of the Renaissance, Industrial, Atomic and Information eras (Earth)

28 triggers (7 per era, one milestone per era), 92 events (84 button choices + 8 chance follow-ups), 156 text keys,
10 event pictures requested. Pure XML: no Python hook. Validator: `ERRORS: 0  WARNINGS: 0` (see the end).

## Files

| file | content |
|---|---|
| `Modules\Horizons\Horizons_EL_CIV4EventTriggerInfos.xml` | 28 triggers, grouped by era |
| `Modules\Horizons\Horizons_EL_CIV4EventInfos.xml` | their 92 events |
| `XML\GameText\Modules\Horizons\Horizons_EL_CIV4GameText.xml` | 156 keys (English only) |
| `art_requests_EL.tsv` | 10 pictures, kind `event`; the notes column names the triggers that use each picture |
| `_work\gen_el.py` | **single source of truth** (derived from round 1's `EV\_work\gen_ev.py`). All four files above are generated from its data block. Edit there and run `python gen_el.py` (`--table` prints the table below). It refuses to finish if a batch rule is broken. Do not hand-edit the XML. |
| `_work\verify_el.py` | independent check of the generated files against the live mod. It checks element order against `C2C_CIV4EventSchema.xml` and each trigger's tech window (AndPreReqs before ObsoleteTechs). It checks that every required building unlocks in time, is not obsolete inside the window, and is not replaced inside it. It also checks units, specialists, text keys and placeholders. |
| `_work\core_era.py`, `bfind.py`, `binfo.py`, `dump_events.py` | the calibration and survey scripts behind the numbers (core events of the same eras, building facts) |

Integration:
- The two info files go to `Assets\Modules\Horizons\`.
- The text file goes to `Assets\XML\GameText\Modules\Horizons\`.
- The pictures go to `Assets\Art\Event_Images\Horizons\<id>.dds`, with the ids from `art_requests_EL.tsv`. 21 triggers reference one of the ten pictures. The other 7 (Deserter Company, Scandalous Altarpiece, Patent Race, Gold Rush, Sound Barrier, Atomic Defector, Viral Video) have no `EventArt`, as many core triggers do.

No core file needs to change. A fresh game is required, because the per-game active flag of a trigger is rolled at game start.

## Trigger table

Era gate: every non-milestone trigger requires the era's "lifestyle" tech (`TECH_RENAISSANCE_LIFESTYLE` x50,
`TECH_INDUSTRIAL_LIFESTYLE` x61, `TECH_ATOMIC_LIFESTYLE` x71, `TECH_INFORMATION_LIFESTYLE` x86). These are the
era-entry techs that most of each era's techs require. The trigger then goes obsolete with the next era's lifestyle
tech, or earlier where the story needs a tighter window (marked below). The `Era` of every TriggerText is `NONE`; the
DLL picks a text only when its era is NONE or equals the player's current era, so era-tagged texts would add nothing here.

| Trigger | Era | Condition | iWeight | Choices |
|---|---|---|---|---|
| FORBIDDEN_PAMPHLET | Ren | Printer's Workshop | 40 | seize the presses (gold 300-600; 2 anger) / let it circulate (400 culture) / put the author on the payroll (-500 gold; +2 culture on the workshop, 5 festival turns) |
| BULB_MANIA | Ren | Bank | 35 | tax the frenzy (gold 300-800; 50 percent: crash = 1 turn disorder + 3 anger) / ban bulb futures (1 anger) / plant the royal gardens (-600 gold; 300 culture, 15 festival turns) |
| LONGITUDE_PRIZE | Ren | Commercial Port; Navigation | 35 | pay the clockmaker (-800 gold; +3 gold on the port) / back the astronomers (+10 percent of current research) / keep the money (gold 400-600; 1 anger) |
| VARIOLATION | Ren | Doctor's Office or Surgeon's Office; city size 8+; Enlightenment | 35 | inoculate by decree (-500 gold; +2 health; 20 percent: -1 pop + 2 anger) / volunteers only (-200 gold; +1 health) / forbid it (10 festival turns; 35 percent: -1 pop + 1 anger) |
| DESERTER_COMPANY | Ren | Garrison; Flintlock; picks a met civ at peace that knows Flintlock and shares a border | 30 | enlist them (-400 gold; 2 Musketmen; relations -1) / send them home (relations +1) / let them settle (+1 pop; relations -1) |
| SCANDALOUS_ALTARPIECE | Ren | Portrait Painter; obsolete at Photography (x62, when the painter is replaced) | 35 | hang it as it is (600 culture; 1 anger) / paint out the drunk (10 festival turns) / buy it for the palace (-500 gold; +2 culture on the painter) |
| FIRST_EXCHANGE (milestone) | Ren | first Stock Market; obsolete at Atomic Lifestyle | -1 | public holiday (800 culture, 15 festival turns) / charter the exchange (+3 gold on it) / sell the listing rights (gold 600-1000) |
| GAUGE_WAR | Ind | Railroad Station | 35 | decree a standard gauge (-1200 gold; +3 production on the station) / leave both gauges (gold 300-600) / let the big company swallow the small (+2 production; 3 anger, 1 turn disorder) |
| FACTORY_STRIKE | Ind | Factory; Labor Unions | 40 | subsidise the demands (-900 gold; +1 happy) / send in the troops (+2 production on the factory; 3 anger, 1 turn disorder) / arbitration (-400 gold; 10 festival turns) |
| PUMP_HANDLE | Ind | Artesian Well; city size 10+; Statistics; obsolete at Medicine (x67) | 40 | take the handle off (+1 health; 2 anger; iAIValue 50) / pipe in clean water (-1500 gold; +2 health, 5 festival turns) / quarantine the district (-1 pop) |
| PATENT_RACE | Ind | Telegraph Station; obsolete at Telephone (x68) | 45 | grant it to the first filer (gold 500-1000) / void both and publish (+12 percent of current research) / buy both patents (-1000 gold; 1 free Engineer) |
| GOLD_RUSH | Ind | Mine (Gold) | 30 | open the diggings (+1 pop; 2 anger) / grant it to the company (gold 600-1400) / survey and auction the claims (-300 gold; +3 gold on the mine) |
| STOLEN_BLUEPRINTS | Ind | Factory; picks a met civ at peace that knows Assembly Line | 30 | hire him (-700 gold; +3 production on the factory; relations -2) / have him draw everything (600 espionage points against that civ; relations -1) / hand him over (relations +1) |
| FIRST_RAILWAY (milestone) | Ind | first Railroad Station; obsolete at Information Lifestyle | -1 | free excursions (1000 culture, 15 festival turns) / extend the line (+3 production on the station) / sell shares (gold 1000-1800) |
| DUST_BOWL | Atom | Megafarm; city size 6+; obsolete at Ecology (x80) | 35 | shelterbelts (-1500 gold; +1 health) / keep ploughing (gold 800-1600; 50 percent: -1 pop + 2 anger) / let the fields go to grass (-2 food on the Megafarm; +1 health) |
| RADIO_PANIC | Atom | Local Radio Station | 35 | fine the station (gold 300-600; 1 anger) / hire the writer (-800 gold; +3 culture on the station) / broadcast it again (800 culture; 1 turn disorder) |
| REACTOR_INSPECTION | Atom | Nuclear Plant | 40 | full overhaul (-2000 gold; +1 health) / trust the director (25 percent: -2 health + 3 anger) / publish the report (+3 research on the plant; 2 anger) |
| MOULD_IN_THE_DISH | Atom | Vaccine Lab; obsolete at Modern Health Care (x79) | 35 | pilot plant (-1500 gold; +2 health) / publish it (+12 percent of current research) / sell the rights (gold 1000-1800; 1 anger) |
| SOUND_BARRIER | Atom | Airfield; Jet Propulsion | 35 | fly it in public (-800 gold; 1500 culture, 10 festival turns) / fly it in secret (1 free Fighter) / sell the flight data (gold 800-1400) |
| ATOMIC_DEFECTOR | Atom | Laboratory; Fission; picks a met civ at peace that knows Fission | 30 | asylum and a laboratory (1 free Scientist; relations -2) / debrief and trade him (1000 espionage points; relations -1) / send him back (relations +1) |
| FIRST_TELEVISION (milestone) | Atom | first TV Studio; obsolete at Nanotech Lifestyle | -1 | variety show in every square (1500 culture, 15 festival turns) / national network (+4 culture on the studio) / sell advertising (gold 1500-2500) |
| STRANDED_SATELLITE | Info | Communications Satellite | 35 | claim the insurance (gold 2000-3000) / nurse it into orbit (-500 gold; +3 gold on the satellite) / make it a test bed (+10 percent of current research) |
| DATA_LEAK | Info | E-Bank | 35 | guarantee every account (-2500 gold; 15 festival turns) / hire the young man (-800 gold; +3 espionage on the E-Bank; 2 anger) / leave it to the courts (3 anger) |
| OPEN_SOURCE | Info | Software Firm; Online Community | 35 | switch the civil service (gold 1000-2000; -2 gold on the firm) / fund the volunteers (-1000 gold; +4 research on the firm) / protect the firms (+3 gold on the firm; 2 anger) |
| MILLENNIUM_BUG | Info | Computer Network; obsolete at Machine Learning (x92) | 40 | check every line (-2500 gold; 10 festival turns) / patch the essentials (-1000 gold; 25 percent: 1 turn disorder) / trust the systems (40 percent: 2 turns disorder + 2 anger) |
| DOTCOM_BUBBLE | Info | E-Stock Market | 35 | raise interest rates (1 anger) / let it run (gold 1500-3500; 50 percent: crash = 1 turn disorder + 3 anger) / steer it into infrastructure (-1000 gold; +3 commerce on the exchange) |
| VIRAL_VIDEO | Info | Social Networks | 35 | make the grandmother an ambassador (-500 gold; 1500 culture; 1 free Celebrity) / let advertisers bid (gold 1200-2400; 1 anger) / protect the family (10 festival turns) |
| BOOK_OF_LIFE (milestone) | Info | first Bioinformatics Lab; obsolete at Transhuman Lifestyle | -1 | publish it for everyone (3000 culture, 15 festival turns) / found an institute (+5 research on the lab) / license the data (gold 3000-5000) |

Tech windows (column x, from `verify_el.py`):

| Era | trigger: window |
|---|---|
| Renaissance | Pamphlet 51-61, Bulb 50-61, Longitude 53-61, Variolation 56-61, Deserters 54-61, Altarpiece 51-62, Exchange 55-71 |
| Industrial | Gauge 63-71, Strike 67-71, Pump 62-67, Patent 65-68, Gold Rush 61-71, Blueprints 65-71, Railway 63-86 |
| Atomic | Dust 71-80, Radio 71-86, Reactor 79-86, Mould 71-79, Sound Barrier 79-86, Defector 76-86, Television 76-99 |
| Information | Satellite 88-99, Leak 90-99, Open Source 90-99, Millennium 86-92, Bubble 91-99, Viral 90-99, Genome 91-110 |

## Design decisions

1. **Every trigger is non-recurring and picks a city** (`bPickCity` on the trigger and on all 92 events) with a required
   building. Because nothing recurs, permanent effects are allowed everywhere. These are `iHappy` / `iHealth`, free
   specialists, and `BuildingExtraYields` / `BuildingExtraCommerces`. The engine's "remembered once" replay rule
   cannot drop a duplicate here. Each trigger fires at most once per player per game.
2. **Building bonuses only where the trigger requires exactly that building** (generator rule). The one any-of list,
   Variolation (Doctor's Office or Surgeon's Office, since the first can be replaced by the second inside the
   window), therefore uses plain `iHealth`.
3. **Not used, on purpose**:
   - `iFood` / `iFoodPercent`: replayed on every recalculation.
   - `BuildingExtraHappies` / `BuildingExtraHealths`: they set the value instead of adding to it.
   - `iInflationMod`, `iFreeUnitSupport`, `UnitCombatPromotions`: permanent player-wide modifiers.
   - `bProbabilityBuildingMultiply`: with many Factories it would let one trigger dominate the era's pool.
   - Python callbacks.
   - Unit experience (`iUnitExperience`): it works only on a unit picked by a unit-type trigger. That would mean a unit
     anywhere on the map, chosen from a hand-made list of unit types. Free units (2 Musketmen, 1 Fighter) and three
     relations events carry the military and diplomatic side instead.
4. **The always-available choice.** Every trigger has at least one choice with no gold cost, tech, research percent,
   culture or population loss, so the popup can always open. All milestone choices are free and positive. The milestone
   weight is -1, which fires as soon as the condition holds, once per player; this is the same pattern as round 1's Sol
   Chronicle.
5. **Relations events.** Deserter Company, Stolen Blueprints and Atomic Defector use `bPickPlayer`, which means a met
   civilization at peace with us.
   - **Attitude pairs.** `iAttitudeModifier` always comes with an equal `iOurAttitudeModifier`. `canDoEvent` greys out
     an attitude choice against a human other player unless the "our" modifier is non-zero. Core
     `EVENT_SPY_DISCOVERED_1` and `EVENT_ASSASSIN_DISCOVERED_*` use the same pairing.
   - **No research percent.** None of the three offers `iTechPercent`. `isValidEventTech` rejects any tech the other
     player does not know, so such a choice would often be greyed out.
   - **`OtherPlayerHasTech`.** In `CvPlayer::canTrigger` the object is the candidate other player, so the test is "the
     other civilization knows X". It keeps "a physicist from their atomic programme" from naming a civilization that
     has no atomic programme.
   - **`iOtherPlayerShareBorders` 1.** Used on Deserter Company only, because that text says the soldiers marched
     across the border. It has 9 live uses.
   - **Placeholders.** In these popups `%s1_civ_adjective` is the OTHER civilization. In world news `%s1` is our own
     civilization and `%s4` the other one. The generator enforces this per text kind.
6. **Follow-ups** (`AdditionalEvents`, 20-50 percent):
   - Chains are one level deep, and every follow-up has a `LocalInfoText`.
   - A follow-up never costs gold or needs a tech.
   - Population loss in a follow-up appears only on triggers whose `iMinPopulation` (6, 8) keeps the city above 1.
7. **Magnitudes.** These are calibrated against core events of the same eras (`_work\core_era_full.txt`). Core values:
   - Jail -1000 gold.
   - Federal Reserve -500 to -2000.
   - Sheriff -200 to -2200.
   - Refinery explosion -5000.
   - Dock strike -1250 to -3250.
   - Iditarod 500 to 5000 culture.
   - Boilers +900 to 5900.
   - Fuel additives +1100 to 8100.
   - Laboratory 35 percent research.
   - Spy / assassin events 300 to 2500 espionage points.

   The EL bands per era are:

   | era | gold costs | gold gains | culture |
   |---|---|---|---|
   | Renaissance | 200-800 | up to 1000 | 300-800 |
   | Industrial | 300-1500 | up to 1800 | 1000 |
   | Atomic | 800-2000 | up to 2500 | 800-1500 |
   | Information | 500-2500 | up to 5000 | 1500-3000 |

   Other values:
   - Research percent 10-12 (core 35).
   - Permanent building bonuses +2 to +5: about the base yield of the building, or less.
   - Happiness and health +/-1 or +/-2.
   - Anger 1-3, disorder 1-2 turns (core Dock Strike uses 10), festival 5-15 turns.
   - Gold and espionage carry `bGameSpeedScale`.
8. **Weights** 30-45 for ordinary triggers. Core non-recurring triggers of these eras use 1-200, typically 20-50. The two
   narrowest windows (Patent Race x65-68, Pump Handle x62-67) get 45 / 40. Weight sum per era is 210-220. The engine
   rolls an event in only about 9-10 percent of turns in these eras (`iEventChancePerTurn`), so weights shift shares and
   do not add popups. `iPercentGamesActive` is 100, like 478 of the 479 core triggers.
9. **Text**:
   - All original, with no real person, company or party named.
   - Real episodes inspired several events: tulip mania, the longitude prize, variolation, the Broad Street pump, the
     gauge war, the telephone patent race, the gold rushes, the Dust Bowl, the radio drama panic, penicillin, the sound
     barrier, the millennium bug, the dot-com bubble, open-source software, and the genome project.
   - Popup bodies are 54-71 words, and buttons say what the player does.
   - Religious wording is kept generic (temple, priests, saints, clergy).

## DLL facts relied on (read in `HorizonsDev\engine\c2c\Sources`)

Everything in the memory note `c2c-event-authoring-gotchas.md` applies. In addition:

- **`CvPlayer::isEventTriggerPossible`.** `AndPreReqs`: all are required. `ObsoleteTechs`: any one ends the trigger.
  `isTriggerFired` stops a non-recurring trigger after its first applied choice.
- **`CvCity::isEventTriggerPossible`.** `iMinPopulation` is tested on the picked city when `bPickCity` is set, and on
  the empire total otherwise.
- **`CvCity::applyEvent`.**
  - `FreeUnit` / `iNumFreeUnits` on a city event spawn the units in the picked city.
  - `BuildingExtraYields` and `BuildingExtraCommerces` add to that city only.
  - A negative building yield is legal; core `BUILDING_CHILD_LABOR_CREW` takes -1 production.
- **`CvPlayer::applyEvent`.** `iEspionagePoints` go to our team against the other player's team, scaled by game speed
  when `bGameSpeedScale` is set.
- **`initTriggeredData`.**
  - The popup text gets: `%s1` the other civilization's adjective, `%s2` the city, `%s5` the building.
  - World news gets: `%s1` our adjective, `%s2` the city, `%s4` the other civilization.
  - `%s5_building` is not used in this batch.

## Things I am not sure about - please look at these

* **Frequency.** Non-recurring triggers with weights 30-45 against a pool of eligible core triggers mean that each of
  these events appears in only a minority of eras, on any speed. I estimate one game in three to one in two. If play
  shows them too rare, raise the weights in `gen_el.py` rather than making them recurring, since permanent effects are
  only safe on non-recurring triggers.
* **Lifestyle techs as era gates.** They are prerequisites of most of each era's techs, so a normal player gets them
  early in the era. A player who delays one keeps the previous era's events open a little longer. This is harmless.
* **`OtherPlayerHasTech`** has only 2 live uses (core Nationalism and Flight triggers). I rely on reading
  `CvPlayer::canTrigger` for its meaning, as quoted above, and have not seen it in play.
* **Short windows.** Factory Strike (x67-71), Patent Race (x65-68) and Pump Handle (x62-67) are short by design (the
  story ends with Telephone / Medicine / the next era). A fast-teching player may never see them.
* **Speed scaling.** It is uneven, as in round 1: gold, espionage and anger scale with game speed, but disorder turns,
  festival turns and city culture do not.
* **AI choices.** The AI values gold at face value and research percent at zero without `TechFlavors`, so AI players will
  mostly take gold or free choices. That is harmless.
* **Missing pictures.** As in round 1, I do not know what the popup does if a referenced DDS is missing. Make sure the
  10 pictures exist before the module is switched on, or remove the `EventArt` lines of the missing ones in `gen_el.py`.
* **Batch EE overlap.** Batch EE (late Medieval) has triggers that stay open into the early Renaissance (obsolete at
  Humanism, Gunpowder, Divine Right, Mercantilism, Scientific Method). There is no thematic overlap with EL, and no Type,
  key or picture collides (checked with `hz_validate.py staging/EL staging/EV staging/EE`: only round 1's six expected
  cross-batch wonder references).

## Validator

```
python HZ\tools\hz_validate.py HZ\staging\EL
  files: 3  (EventInfo x1, EventTriggerInfo x1, TEXT x1)
  new buildings: 0 (WW 0, NW 0, regular 0); events: 92; triggers: 28; text keys: 156
  ERRORS: 0   WARNINGS: 0

python HZ\tools\hz_validate.py HZ\staging
  files: 48 ... events: 282; triggers: 91; text keys: 1397
  ERRORS: 203   WARNINGS: 0      <- all 203 in batches LD and PJ (round-2 work in progress); none in EL, EV or EE

python HZ\tools\hz_validate.py HZ\staging\EL HZ\staging\EV HZ\staging\EE
  ERRORS: 6   WARNINGS: 0        <- round 1's six expected EV references to wonders staged in HI / HR / HT

python HZ\staging\EL\_work\gen_el.py      -> self-check OK
python HZ\staging\EL\_work\verify_el.py   -> all checks passed (1 note: Doctor's Office may be replaced by Surgeon's Office inside the Variolation window; the trigger accepts either)
```
