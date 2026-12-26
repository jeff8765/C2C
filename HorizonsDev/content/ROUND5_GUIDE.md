# Horizons, round 5 "Epics" - guide for content authors

You are adding content to **Caveman2Cosmos (C2C)**, a very large Civilization IV: Beyond the Sword mod, as part of an
add-on module called **Horizons**. Rounds 1-4 (334 buildings and wonders, 17 trade goods, 155 event triggers, 38 units,
4 tile improvements, projects, leaders, guide pages, about 800 painted pictures) are installed and load cleanly in the
real game. The player's brief for round 5, in full: **"Let's add more things to make it even more epic!"**

Read first, in this order: this file, `content\ROUND2_GUIDE.md` (paths, ground rules, art request format - all still
binding), `content\AUTHOR_GUIDE.md` (file skeletons, naming, text rules), `content\ROUND4_GUIDE.md` (the event tools
table and event rules), and the memory files named in the round-2 guide - above all `c2c-event-authoring-gotchas.md`.
`HZ` = `<mod root>\HorizonsDev`, `MOD` = the mod root (read-only for you).

## The idea

Round 4 was the funny side of history. Round 5 is the **grand** side: the undertakings people chased for generations
and the races nations ran to be first. Two new systems, both new to the pack (C2C itself has only about twenty small
quests inherited from the base game):

* **World Races** - real historical "firsts" (the Pole, the summit, the Longitude Prize, the first flight, the Moon ...).
  A race opens for **every** civilization at the same moment, sits in each player's quest log, and the first
  civilization to meet the goal wins a one-of-a-kind **trophy** (a building no city can construct). Everyone else is told
  who won and their quest closes.
* **Sagas** - storylines that run through the whole game. A saga is a chain of **chapters**; each chapter is a quest in
  the quest log with a concrete goal; finishing it offers a choice of rewards and opens the next chapter. The last
  chapter grants the saga's **crown**, a legendary building that is the payoff for a game-long effort.

Everything must be **true** history (legends told as legends: "the story goes", "Herodotus says"). Grand, not grim:
no glorifying war or conquest, no "discovery" of places where people already lived told as if nobody did - name the
local guides and peoples where the history does (Tenzing Norgay and Edmund Hillary together; Matthew Henson beside Peary).
Real people, places and institutions may be named where accurate; no living private persons; no brands or trademarks
as item names; nothing from novels, films or games.

## How the engine runs quests (read in this DLL; every claim has a line you can check)

Source: `HZ\engine\c2c\Sources\CvPlayer.cpp` (line numbers of this build), `CvCity.cpp`, `CvPlot.cpp`, `CvUnit.cpp`.

1. **A quest is an event with `<bQuest>1</bQuest>` and a `<QuestFailText>`.** When it "occurs" the engine puts its
   `Description` (plus its effect help) into the player's quest log (`setEventOccured`, 20699-20712). So the quest
   event's Description IS the quest-log line: write it as `Title[PARAGRAPH:1]Goal, stated exactly`, like the live
   `TXT_KEY_EVENT_HORSE_WHISPERING_1` (`MOD\Assets\XML\GameText\Events_CIV4GameText.xml`).
2. **Only quest events stay "occurred".** Every non-quest event expires two turns after it happened
   (`checkExpireEvent`, 22762-22769) and `getEventOccured` then returns nothing (20667-20679), so `PrereqEvents` on a
   non-quest event only works for two turns. Quest events stay until they are cleared or expire.
3. **A quest expires (with its fail text) when** (22771-22840): a tech in the `ObsoleteTechs` of the trigger that
   created it is known; the city or unit recorded in that trigger's data is gone; the recorded other player is dead.
   So: a trigger that creates a quest must have no `ObsoleteTechs` unless you want the quest to die at that tech;
   recorded city = the city picked by `bPickCity` (or the nearest city when a plot is picked, 21106-21109).
4. **A quest is completed by a "done" trigger**: `<iWeight>-1</iWeight>` (tested every turn for every player, outside
   the random roll: `doEvents` 22641-22647), `<PrereqEvents>` = the quest event, plus the goal conditions. Its choices
   carry `<ClearEvents>` of the quest event at 100 (applied before anything else, 21855-21893): the quest leaves the log.
5. **`bGlobal` makes a race.** A trigger with `<bGlobal>1</bGlobal>` is marked fired for every player once anybody
   fires it (`setTriggerFired`, 20796-20811). An event with `<bGlobal>1</bGlobal>` is set as occurred for every player
   (20714-20725) - for a quest event that means it appears in **every** player's quest log at once - and its
   `ClearEvents` clear the listed event for every player, with the quest's fail text shown to everyone except the
   player who applied it (21862-21868, `expireEvent` 22713-22744). This is exactly how the base game's own quests
   (`EVENTTRIGGER_HORSE_WHISPERING_DONE`, `EVENT_HORSE_WHISPERING_DONE_1` in `MOD\Assets\XML\Events\`) work.
6. **`AdditionalEvents` at chance 100 apply another event at once, after the clears** (22172-22183, needs
   `canDoEvent`). This is how a saga chapter opens the next chapter's quest. One level deep only (the installed DLL's
   AI recurses through `AdditionalEvents` without a cycle guard).
7. **Which conditions a trigger can test** (`initTriggeredData` 20911-21416, `isEventTriggerPossible` 23030-23167,
   `CvCity::isEventTriggerPossible` about 18300-18492, `CvPlot::canTrigger` 11996-12157, `CvUnit::getTriggerValue`
   24942-25012):
   * **always**: techs (`AndPreReqs`, `OrPreReqs`), `ObsoleteTechs`, `PrereqEvents`, `Civic`, `iMinTreasury`,
     `PrereqPlayerMinProperties` / `PrereqPlayerMaxProperties`, `iMinOurLandmass`, `iMinMapLandmass`.
   * **city goals** (`<bPickCity>1</bPickCity>`; the city is chosen among those that pass): `BuildingsRequired` =
     the city has at least one ACTIVE building of the list (`iNumBuildings` just has to be at least 1; a building that
     has been replaced is not active - list the whole replacement chain), `iMinPopulation` / `iMaxPopulation` (the
     city's citizens), religions / corporations in the city (`bHolyCity`, `bHeadquarters`), `iAngry` negative = at least
     that many more happy than unhappy, `iUnhealthy` negative likewise for health, `PrereqMinProperties` /
     `PrereqMaxProperties` (city crime, education, tourism, pollution ...), and with `iNumPlotsRequired` the plots of the
     city's radius.
   * **empire goals** (no `bPickCity`): `BuildingsRequired` + `iNumBuildings` N = the SUM of the empire's copies of the
     listed buildings is at least N (20980-20996); `iMinPopulation` = total population of the empire; `iNumReligions`
     / `iNumCorporations` with or without a list; `iNumPlotsRequired` N with `bOwnPlot` and plot conditions = at least
     N such plots in the empire (21082-21102; leave `bOwnPlot` out to search the whole map).
   * **plot conditions** (`CvPlot::canTrigger`): feature, terrain, improvement, bonus, route (any of each list),
     `iPlotType`, `bOwnPlot`, and `bUnitsOnPlot` with `UnitsRequired` + `iNumUnits` 1 = one of the player's units of
     those types stands on the plot. That is how "be the first to stand at X" is written.
   * `iNumBuildingsGlobal` is BROKEN in this DLL (it counts the triggering player's own buildings once per living
     player, 21247-21270). Do not use it.
8. **What a choice can give.** Everything in the ROUND4_GUIDE tools table. A building is granted with `Building` +
   `iBuildingChange` 1 on an event with `<bPickCity>1</bPickCity>`, and only when the trigger's data has a city
   (`bPickCity`, or a picked plot -> the player's nearest city), `CvPlayer::applyEvent` 22032-22035 ->
   `CvCity::applyEvent` 18737-18744 (no cost, tech or prerequisite check; refused if the city already has it).
   Proven in round 4 (four memorials). Gold: `iGold` (+`iRandomGold`, same sign) with `bGameSpeedScale` 1. Golden age:
   `bGoldenAge`. Great person: `FreeUnit` + `iNumFreeUnits`. Research: `iTechPercent` <= 10 and only on triggers that
   are obsolete by TECH_STELLAR_ENGINE at the latest (int32 overflow on the capstone in the original DLL).
9. **The leak rule.** A `-1` trigger whose choices are all impossible re-fires every turn and leaks trigger data. Every
   trigger needs at least one choice that can always be applied: no gold cost, no tech percent, no culture, no
   population loss, no building the city might already have. A positive gold gift, a golden age, happy turns or a free
   great person are always applicable.

## The patterns

### World Race (batch SR)

```
EVENTTRIGGER_HZ_SR_<RACE>          the race opens            iWeight -1, bGlobal 1, AndPreReqs = the opening tech,
                                                             NO bPickCity / plot / ObsoleteTechs, WorldNewsTexts
                                                             "The race to ... has begun", one event:
  EVENT_HZ_SR_<RACE>_OPEN          bGlobal 1, no effects, AdditionalEvents = the quest at 100 (see below)
  EVENT_HZ_SR_<RACE>_QUEST         bQuest 1, bGlobal 1, QuestFailText ("Another nation got there first ...")
EVENTTRIGGER_HZ_SR_<RACE>_DONE     the race is won           iWeight -1, bGlobal 1, PrereqEvents = the quest,
                                                             goal conditions (techs + city / plot / unit), a city in
                                                             the data if a choice grants the trophy, WorldNewsTexts
                                                             "%s1 ... won the race to ...", 2-3 choices:
  EVENT_HZ_SR_<RACE>_DONE_1..3     bGlobal 1, ClearEvents = the quest at 100; one grants BUILDING_HZ_<TROPHY>
```

Why each piece: the opening trigger is global so it fires once in the whole game, when the FIRST civilization knows
the opening tech, and its global quest puts the race into every quest log at that moment (no trigger data per player,
so no leak for civilizations that come later). The done trigger is global, so only the winner ever fires it. The
winner's choice clears the quest from every log; the others see the fail text, and the world news names the winner.

Why the OPEN event between the opener and the quest (found by author-SR, verified in `CvPlayer::initInGame` 558-590):
a civilization that enters the game later (a Revolution split) gets a global trigger marked fired only if another
player still holds an event - expired ones count - created by that trigger. The quest is erased when the race is won,
so without a lasting non-quest event the newcomer would re-fire the opener every turn with no applicable choice (the
quest is refused once the done trigger has fired) and leak trigger data. The OPEN event stays (expired) in every
player's record and closes that hole.

Keep the opening trigger free of cities and plots (its data would bind the quest to one city of the opener: if the
opener lost that city the race would vanish for everybody). The goal must be reachable on any ordinary Earth map:
generic terrain or features (TERRAIN_ICE, TERRAIN_PEAK, the TERRAIN_TRENCH family, FEATURE_ICE ...), a natural wonder
feature only as one alternative in a list. A race that needs a unit at a place should say which units count, and
those units must be ones a player can actually have then (recon, explorer, ship, submarine, aircraft lines of the live
mod; list them all, including later members of the line).

### Saga (batches SA, SB)

```
EVENTTRIGGER_HZ_<B>_<SAGA>_START   iWeight -1, opening tech, no ObsoleteTechs, no bGlobal; one event:
  EVENT_HZ_<B>_<SAGA>_Q1           bQuest 1, QuestFailText; Description = chapter 1 title and goal
EVENTTRIGGER_HZ_<B>_<SAGA>_C1      iWeight -1, PrereqEvents Q1, chapter 1 goal, no ObsoleteTechs; 3 choices:
  EVENT_HZ_<B>_<SAGA>_C1_1..3      ClearEvents Q1 at 100; AdditionalEvents Q2 at 100; rewards
  EVENT_HZ_<B>_<SAGA>_Q2           bQuest 1 ... (chapter 2 goal, may name a tech not yet known)
EVENTTRIGGER_HZ_<B>_<SAGA>_C2      ...
...
EVENTTRIGGER_HZ_<B>_<SAGA>_C<last> choices grant the crown (all of them, plus different extras)
```

A chapter's quest appears the moment the previous chapter is done, so the quest log always shows what comes next
("when your scholars know Astronomy, ..."). The chapter trigger carries the tech. Consequences to design for:

* Q(k+1) is recorded with the city chapter k picked; if that city is lost, the saga ends there (write the fail text
  for that: "The city that carried the saga has fallen ..."). Prefer empire goals (no city) for chapters whose
  choices grant no building.
* Each player runs each saga once; AI players run them too and pick choices by value (gold at face value, a granted
  building as 2x its cost or about 300 for an unbuildable one) - so the AI will usually take the relic.
* Chapters fire with `iWeight -1`: as soon as the goal is met. A big empire meets empire-wide counts at once; prefer
  goals that do not simply scale with size (one city of a size, a building, a property level, a number of religions,
  a few special plots) and keep counts modest.
* Goals must be reachable by every civilization on any map, with buildings any civilization can build. Never require
  one specific World Wonder (only one civilization in the game can own it) - a wonder may be one entry of a list
  that also holds ordinary buildings.

### Trophies, relics and crowns (event-only buildings)

Written like the round-4 memorials (`HZ\staging\QZ\Modules\Horizons\Horizons_QZ_CIV4BuildingInfos.xml`): `iCost -1`,
no `PrereqTech`, no instance limits (`iMaxGlobalInstances` / `iMaxPlayerInstances` would count against the city's
wonder limit and add nothing), `iConquestProb 100` (a captured relic changes hands - that is part of the drama),
`bNukeImmune 1`, a `MapCategoryTypes` block (MAPCATEGORY_EARTH unless the goal is in space), `ArtDefineTag`, no
`MovieDefineTag` (a granted building never shows a splash). Strength:

| kind | how many | envelope |
|---|---|---|
| race trophy | one per race, world-unique by construction | a good World Wonder of the race's era (read four live ones) |
| saga relic | at most 3 per saga, one copy per player | a good National Wonder of the chapter's era |
| saga crown | one per saga, one per player | the strongest wonders of the final chapter's era; empire-wide effects allowed |

Gold means nothing to a big late empire (the player's own game makes 639,000 gold a turn); prefer lasting effects,
great people, golden ages and happy turns over gold. Remember the city-local vs player-wide tag list in
`c2c-xml-validation-gotchas.md`.

## Batches of this round

Codes are fixed (files `Horizons_<CODE>_*.xml`, Types `..._HZ_<CODE>_...` for events and triggers, `BUILDING_HZ_<NAME>`
for buildings, `UNIT_HZ_<NAME>` for units).

| code | what | size | author |
|---|---|---|---|
| SR | **World Races** + their trophies (+ at most 4 expedition units if a race needs one no live unit provides) | 14 races | author-SR |
| SA | **Sagas I** - knowledge and the sky: The Library, The Stars, Flight | 3 sagas x 5-6 chapters | author-SA |
| SB | **Sagas II** - the wide world: The Silk Road, The Map, Healing | 3 sagas x 5-6 chapters | author-SB |
| SG | generated guide pages "Epics 1-N", hints, great-people names | - | coordinator |

The player's own long game (161 cities, a vast treasury) is at the **Transhuman** research front (corrected by the
review: "Ancient" was the game-average era incl. NPC slots): every Earth race and chapters 1-5 of every saga will fire
within about six turns of install there. Spread over all eras, Prehistoric to Stellar; the Sol endgame (Mars, the outer planets, orbital cities)
is the mod's late game - use it for the last chapters and the late races.

### SR - World Races (author-SR)

Fourteen, spread over the eras. Candidates (all real; choose, swap in others of the same kind, check each against the
live mod and rounds 1-4 - e.g. round 1 has a Montgolfier wonder, the Sol Chronicle milestones of round 1 already mark
the first colonies on each body, round 3 has orbital census events):
Ancient / Classical - the voyage round Africa for Pharaoh Necho II (Herodotus' story, about 600 BC); measuring the
Earth (Eratosthenes, about 240 BC). Renaissance - the first circumnavigation (Magellan's fleet, Elcano, 1519-22); the
Longitude Prize (1714; John Harrison's sea clocks). Industrial - around the world against the clock (Nellie Bly and
Elizabeth Bisland raced each other, 1889-90); the Golden Spike (two railroad companies building toward each other,
1869); the North Pole (Peary and Henson 1909 - claims disputed, say so); the South Pole (Amundsen 1911, Scott a month
later). Atomic - the nonstop Atlantic flight for the Orteig Prize (1927); the summit of the highest mountain (Tenzing
Norgay and Edmund Hillary, 1953); the double helix (1953, a race between laboratories); the first satellite (1957);
the first person in orbit (1961); the Moon (1969); the deepest point of the ocean (the bathyscaphe Trieste, 1960).
Information - the chess machine that beat the world champion (1997); the human genome (2000-03, a public and a
private effort raced). Later eras - two or three invented races of the Sol age in the same spirit (first footprints on
Mars, the first habitat of a million, sailing Titan's seas ...).
Each race: an event picture for the opening and one for the finish (both in your art requests), world news for both,
a trophy, and choices that feel like a national triumph (a golden age is the classic one).

### SA - Sagas I: knowledge and the sky (author-SA)

Three sagas, each five or six chapters from the first ages to the Sol era, each ending in a crown:
* **The Library** - Ashurbanipal's tablets at Nineveh; Alexandria (books copied from every ship in port - Galen's
  story); the House of Wisdom and the translation movement; printing and the Encyclopedie; the digital archive; a
  last library of the Sol age.
* **The Stars** - the Nebra sky disc; Hipparchus' star catalogue; Ulugh Beg's observatory at Samarkand; Galileo's
  telescope; the expanding universe and the space telescopes; an observatory the width of the Solar System.
* **Flight** - kites in ancient China; Abbas ibn Firnas' leap (as legend); Leonardo's notebooks; the first flights of
  balloons and aeroplanes (round 2 already has a Montgolfier wonder - do not retell it, refer to it); the Moon and
  Mars; flight in the Sol age.

### SB - Sagas II: the wide world (author-SB)

* **The Silk Road** - Zhang Qian's mission; the Sogdian caravan merchants; travellers such as Ibn Battuta and Marco
  Polo; the great sea routes (Zheng He's fleets); the container ship (1956); trade across the Sol system.
* **The Map** - the Babylonian map of the world; Eratosthenes; al-Idrisi's map for Roger II (1154); Mercator (1569);
  the Great Trigonometrical Survey that measured the highest mountain; satellites; mapping every body of the Sol
  system. (If SR uses Eratosthenes for a race, SB uses him only in passing - agree with author-SR via the coordinator.)
* **Healing** - the Edwin Smith and Ebers papyri; Hippocrates; Ibn Sina's Canon; vaccination (Jenner 1796, and the
  older variolation of Asia and Africa); penicillin; the genome; medicine of the Sol age. Tell epidemics plainly and
  briefly, never as spectacle.

Overlap rule: each subject belongs to ONE batch. A saga may mention another batch's subject in a sentence, never
build a chapter on it. Check every subject against the live mod and rounds 1-4 (`HZ\survey\all_building_names.txt`,
GameText of `MOD\Assets` incl. modules, `HZ\staging\*`).

## Generator, checker, hand-back

Copy the newest pair: `HZ\staging\QZ\_work\gen_qz.py` + `verify_qz.py` (round 4) and `HZ\staging\OE\_work\gen_oe.py` +
`verify_oe.py` (round 3). Your generator holds every chapter or race in one table and writes the three or four XML
files and the text file. Your checker must at least prove, by reading your XML:
* every quest event has `bQuest` 1 and a `QuestFailText`; every done / chapter trigger has `iWeight -1`, a
  `PrereqEvents` naming exactly its quest, and choices that all clear that quest at 100;
* saga choices (except the last chapter's) all open the next quest at 100; the last chapter's choices all grant the
  crown; no `AdditionalEvents` chain deeper than one level;
* race triggers and race events are all `bGlobal`; opening triggers have no city, plot or `ObsoleteTechs`;
* every trigger has a choice free of every cost (rule 9 above) and `iPercentGamesActive` 100;
* every `Building` granted is one of your event-only buildings and the trigger that offers it has a city;
* every `iTechPercent` is <= 10 on a trigger obsolete by TECH_STELLAR_ENGINE (or leave tech percent out);
* every text key exists, ASCII only, no `%`.
Then `python HZ\tools\hz_validate.py HZ\staging\<CODE>` (ERRORS: 0) and the whole tree.

Hand back as the round-2 guide says: files in `HZ\staging\<CODE>\`, `notes_<CODE>.md` (include a table of every race /
chapter: goal, tech, choices, what the AI will likely do), `art_requests_<CODE>.tsv` (kinds `icon` for every new
building, `event` for every popup picture; concrete, grand subjects - dramatic light, real places and machines), the
validator lines, and an honest list of what you are not sure about.
