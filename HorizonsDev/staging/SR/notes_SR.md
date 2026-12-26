# Horizons batch SR - World Races (round 5 "Epics")

Fourteen World Races from the Ancient to the Stellar era. Each civilization joins a race when it learns the race's
technology: it sees the race's story and the race goes into its own quest log. The first civilization to meet the goal
wins and chooses between a world-unique trophy, a golden age and a great person. Every other civilization that had
joined gets the quest's fail text, and the world news names the winner. 28 triggers, 70 events, 14 event-only trophy
buildings, 168 text keys, 42 picture requests (28 event pictures, 14 icons). Pure XML, no Python, no new units, no
core file changes.

## Files

| file | content |
|---|---|
| `Modules\Horizons\Horizons_SR_CIV4EventTriggerInfos.xml` | 28 triggers: per race an opening trigger and a done trigger |
| `Modules\Horizons\Horizons_SR_CIV4EventInfos.xml` | 70 events: per race OPEN, QUEST and three DONE choices |
| `Modules\Horizons\Horizons_SR_CIV4BuildingInfos.xml` | 14 trophies (`<iCost>-1</iCost>`, no PrereqTech) |
| `XML\GameText\Modules\Horizons\Horizons_SR_CIV4GameText.xml` | 168 keys (English) |
| `art_requests_SR.tsv` | 28 `event` rows (`hz_sr_<race>` opening, `hz_sr_<race>_done` finish) + 14 `icon` rows |
| `_work\gen_sr.py` | **single source of truth**: one table holding every race, its texts, goal, trophy and pictures. Writes all five files above and refuses to finish if a batch rule is broken. `--table` prints the race table, `--units` every unit list. Do not hand-edit the XML. |
| `_work\srdata.py` | reads the live mod (core XML + every module folder the MLF chain loads) for the generator's unit rules |
| `_work\verify_sr.py` | independent post-emit check (imports neither of the above): schema order, the race shape, unit lists re-derived from the live XML, goal terrains present in the map scripts, required buildings and their replacements, trophies, names as the game shows them, DLL facts, text, art rows. Ignores this batch's own files once they are installed in `Assets\Modules\Horizons`. |
| `_work\test_verify_sr.py` | mutation test of the checker: breaks a copy of the output in 20 ways (13 of them against the race shape) and confirms `verify_sr.py` refuses each, and that the unbroken copy passes. The copies live in `_work\_mut` and are deleted afterwards. |
| `_work\survey_units.py`, `_work\units_all.tsv` | survey of all 2,047 live units (domain, combat, techs, impassables, map categories) used while designing |

Integration: the three info files go to `Assets\Modules\Horizons\`, the text file to
`Assets\XML\GameText\Modules\Horizons\`, the pictures to `Assets\Art\Event_Images\Horizons\hz_sr_*.dds`; the 14 icons
get generated art defines `ART_DEF_BUILDING_HZ_<NAME>`.

## How a race runs - the base game's own quest shape

Changed on 2026-11-12 from a global opener (review finding 6, approved by the coordinator). This is the shape of the
base game's quests (e.g. `EVENT_HORSE_WHISPERING_1` / `_DONE_1`): the quest is each civilization's own, and only the
done trigger and its events are global.

```
EVENTTRIGGER_HZ_SR_<R>          iWeight -1, NOT global, NO world news, iPercentGamesActive 100, AndPreReqs = opening
                                tech, bShowPlot 0, the story (TriggerText + picture). No city, plot, unit or ObsoleteTechs.
                                Space races only: BuildingsRequired = a colony core + iNumBuildings 1 (empire count).
  EVENT_HZ_SR_<R>_OPEN          the only choice: not global, no effect, AdditionalEvents = the quest at 100
  EVENT_HZ_SR_<R>_QUEST         bQuest, not global, QuestFailText. Description = "Title[PARAGRAPH:1]exact goal"
EVENTTRIGGER_HZ_SR_<R>_DONE     iWeight -1, bGlobal, PrereqEvents = the quest, the goal, no ObsoleteTechs,
                                world news "%s1 ... won ...", a city in the data (bPickCity, or a picked plot)
  EVENT_HZ_SR_<R>_DONE_1        bGlobal, bPickCity, Building = the trophy, iBuildingChange 1, ClearEvents quest 100
  EVENT_HZ_SR_<R>_DONE_2        bGlobal, bGoldenAge, ClearEvents quest 100     (no city, can always be applied)
  EVENT_HZ_SR_<R>_DONE_3        bGlobal, bPickCity, FreeUnit = a great person, ClearEvents quest 100
```

Engine path (DLL source `HZ\engine\c2c\Sources`, line numbers of this build):

* **Joining.** Each civilization's `doTurn`, and with it `doEvents`, runs at the start of its own turn
  (`setTurnActive` 12271-12276, `doTurn` 3844-3847). `doEvents` tries every iWeight -1 trigger (22641-22647). The
  opener fires for a civilization that knows the tech (and, for a space race, owns the colony core) and has not fired
  it before. A human sees the story popup with one button; an AI applies OPEN at once. Applying OPEN marks the opener
  fired for that civilization only (`applyEvent` 21743-21746 -> `setTriggerFired` 20796-20811). The quest follows
  through `AdditionalEvents`, but only if `canDoEvent` allows it (22172-22183). `setEventOccured` puts it into that
  civilization's own quest log, under its own trigger-data ID (20704-20712).
* **The open race.** The quest never expires on its own: its trigger data hold no city, unit or other player, and the
  opener has no ObsoleteTechs (`checkExpireEvent` 22771-22840).
* **Winning.** The done trigger is tested every turn for every civilization that holds the quest, and the first to
  meet the goal fires it. Applying a done choice marks the global done trigger fired for everybody. Its ClearEvents
  (a global event) then clear every civilization's own quest, with the fail text for all but the winner (21855-21893,
  `expireEvent` 22713-22744). The world news reaches everyone who has met the winner (20838-20855).
* **Joining after a win.** `canDoEvent` refuses a quest once the done trigger that needs it has fired (21689-21708). A
  civilization that learns the opening tech later still sees the story and takes OPEN; the follow-up quest is skipped,
  the opener is marked fired, and nothing leaks. **That is why OPEN, not the quest, is the opener's choice.** With the
  quest as the only choice, such a civilization would fire an opener with no doable choice every turn, and its trigger
  data would leak (the guide's rule 9).
* **New civilizations** (Revolution splits; `CvPlayer::initInGame` 558-590):
  * The openers are their own and fire when they know the techs, so a newcomer can join a race that is still open.
  * If a race has already been won, the newcomer inherits the done trigger as fired. Another player still holds a
    global DONE event of that trigger: non-quest events are only flagged when they expire after two turns (`doEvents`
    22622-22630, `expireEvent` 22713-22744). `initInGame` asks for expired events too (`getEventOccured(.., true)`,
    20667-20679). So the newcomer also gets only the story.

`verify_sr.py` checks the shape for all 14 races:
* The opener is not global, has no world news, and its only choice is `EVENT_HZ_SR_<RACE>_OPEN`.
* OPEN is not global, has exactly the tags Type, Description, AdditionalEvents, Button and iAIValue, costs nothing,
  and its AdditionalEvents are exactly `[(EVENT_HZ_SR_<RACE>_QUEST, 100)]`.
* The quest is not global and carries no effect.
* The done trigger and all three done events are global.
* Nothing reached through AdditionalEvents has AdditionalEvents of its own.
* It also re-reads the DLL lines the shape relies on: the canDoEvent gate on follow-ups, the quest refusal, the kept
  DONE events, `initInGame`, and doTurn at the start of each player's turn.

`test_verify_sr.py` breaks the shape in 13 ways and the checker refuses every one: the quest as the choice, a second
choice, a global opener, opener news, a global OPEN, a global quest, a non-global done trigger, a non-global done event,
chance 50, another race's quest, an effect on OPEN, a second level, a city on the opener.

**Plot races and the nearest city.** Ten done triggers are "one of your listed units stands on plot X anywhere on the
map":
* The shape is `iNumPlotsRequired 1`, `bUnitsOnPlot 1`, `UnitsRequired` + `iNumUnits 1`, with no `bOwnPlot` and no
  `bPickCity`.
* With bPickCity the DLL would first pick one random city and search only its 37 plots (20956-20976). Without it, the
  DLL searches the whole map and records the player's nearest city (21082-21109).
* The bPickCity choices (trophy, great person) apply to that city (22032-22035; `canDoEvent` uses it too, 21528-21535).
* 27 live triggers use the same shape (e.g. EVENTTRIGGER_GREAT_STORY -> EVENT_GREAT_STORY_3 grants a building).
  hz_validate.py accepts it: check_events counts iNumPlotsRequired as providing a city.
* `verify_sr.py` refuses bPickCity on a unit race, and refuses any race that combines bPickCity with a plot search
  (review finding 5, see Longitude below).
* With `iNumUnits` the trigger data also record the picked unit. That is harmless here, because no quest is created
  from a done trigger.

## The races

"Joins with" = a civilization joins the race when it knows this tech (space races: and owns the named colony core).
Trophy effects are city-local unless marked. Every trophy also has `bNukeImmune` and `iConquestProb 100`, so a captured
trophy changes hands.

| # | Race (EVENTTRIGGER_HZ_SR_...) | Era | Joins with | Goal (exactly as the quest line states it) | Trophy and its effects | Other choices | What the AI will likely do |
|---|---|---|---|---|---|---|---|
| 1 | ROUND_LIBYA "The Voyage Round Libya" (Necho II's Phoenicians, Herodotus) | Ancient | Seafaring | a ship on a Tropical Sea plot (open water two plots out, near the equator); galleys need Seafaring, catamarans and triremes can sail at once | **Stele of the Southern Sun**: +4 culture, +1 trade route, ships built here +3 XP, +2 Great Merchant points, tourism +4 | golden age / Great Merchant | takes the stele; AI sea explorers reach tropical seas by themselves, so an AI may win soon after Seafaring |
| 2 | CITY_OF_A_MILLION "The City of a Million" (Augustan Rome) | Classical | City Planning | a city of 45 citizens - the size at which the city's census (`CvCity::getRealPopulation` table, 6985-7080) reads 1,000,000; a long race | **The Golden Milestone**: +2 happy, +2 trade routes, +4 gold, +3 culture, +10 percent gold, +2 Great Statesman points, tourism +6 | golden age / Great Statesman | takes the milestone; AI capitals grow big, an AI often wins; a civilization whose cities are already over 45 wins the turn after it joins |
| 3 | THULE "The Voyage to Thule" (Pytheas of Massalia) | Classical | Ship Building | a ship on a Polar Coast, Polar Sea or Polar Ocean plot (Ice-covered plots cannot be entered) | **Gnomon of Massalia**: +5 research, +2 culture, +2 Great Scientist points, education +10, tourism +2 | golden age / Great Scientist | takes the gnomon; AI exploring boats reach polar coasts eventually |
| 4 | OPEN_OCEAN "Across the Open Ocean" (the Polynesian wayfinders) | Medieval | Cartography | a ship on a Tropical Ocean plot (three or more plots from land, near the equator): the Horizons dhow from Cartography, caravels from Compass, cogs / knarrs / galleasses with Astronomy | **The Great Voyaging Canoe**: +1 happy, +5 culture, ships built here +4 XP, +2 Great Admiral points, tourism +6 | golden age / Great Admiral | takes the canoe; AI dhows and caravels roam the oceans, an AI may well win |
| 5 | LONGITUDE "The Longitude Prize" (Harrison's sea clocks) | Renaissance | Navigation | knowing Navigation, a city with an active Townclock or Watchmaker's Shop (the shop works only with Jewelry); the city need not lie on the coast | **Harrison's Sea Watch**: +3 gold, +5 research, +2 culture, +1 trade route, +2 Great Engineer points, tourism +3 | golden age / Great Engineer | takes the watch; any AI with Navigation and a Townclock wins it at once |
| 6 | AROUND_THE_WORLD "Around the World against the Clock" (Nellie Bly and Elizabeth Bisland) | Industrial | Journalism | knowing Railroad, a powered ship on any Ocean plot: steam, diesel, nuclear ships, submarines and powered merchant ships (sail and ironclads cannot) | **Nellie Bly's Gripsack**: +1 happy, +1 trade route, +6 culture, +2 Great Artist points, tourism +8 | golden age / Great Artist | takes the gripsack; any AI with Railroad and a steamer at sea can win |
| 7 | SOUTH_POLE "The Race to the Pole" (Amundsen; Scott) | Industrial | Meteorology | an explorer (recon or hunter line) on any Ice terrain plot | **Polheim**: +2 health, +3 research, +4 culture, recon and hunter units built here +4 XP, tourism +6 | golden age / Great Hunter | takes the tent; AI explorers rarely head for the ice, a human usually wins |
| 8 | ORTEIG_PRIZE "The Orteig Prize" (the 1927 New York - Paris flight) | Atomic | Flight | a city with a working Airport, Airfield, Commercial Airport or Aerospace Complex (they need the Aircraft resource) and at least one aircraft owned anywhere | **The Orteig Prize**: +1 trade route, +5 culture, aircraft built here +4 XP, +2 Great Engineer points, tourism +8 | golden age / Great Engineer | takes the prize; the AI builds airports and planes anyway, a true race against the AI |
| 9 | NORTH_POLE "The Pole beneath the Ice" (Cook / Peary-Henson claims, Norge, USS Nautilus) | Atomic | Submarine Warfare | a submarine on a water plot covered by Ice (submarines are the only ships with `bCanMoveImpassable` that are not workboats) | **Ninety Degrees North**: +6 research, +2 culture, submarines built here +4 XP, +2 Great Scientist points, tourism +4 | golden age / Great Scientist | takes the marker; AI submarines seldom go under the ice, a human who tries usually wins |
| 10 | EVEREST "The Summit of the World" (Tenzing Norgay and Edmund Hillary) | Atomic | Modern Sports | an explorer or Mountain Infantry on a Peak in cold country: a Peak on Taiga, Tundra, Permafrost, Ice or Jagged terrain (peaks are open to all land units since Mountaineering) | **The Summit Ice Axe**: +3 happy, +1 health, +6 culture, recon units built here +3 XP, tourism +10 | golden age / Great Statesman | takes the axe; AI explorers climb peaks now and then, a human aiming for the cold peaks is usually first |
| 11 | CHESS_MACHINE "The Chess Machine" (Torres Quevedo, Shannon, Turing and Champernowne, 1997) | joins in Atomic, won in Information | Computer Science | knowing Information Lifestyle, a city of 25 citizens with a Supercomputer or Optronic Supercomputer | **The Champion's Chessboard**: +10 research, +4 culture, +10 percent research, +3 Great Scientist points, education +20, tourism +4 | golden age / Great Scientist | takes the board; the AI builds supercomputers in big cities, a fair race |
| 12 | ASTEROID "Footprints on an Asteroid" (invented; NEAR, Hayabusa, OSIRIS-REx as history) | Nanotech | Planetary Colonization + owning a Space Colony - Cislunar | space maps only: a crewed spacecraft on an Asteroid Surface plot | **Asteroid Sample Vault**: +20 production, +15 research, +3 Great Engineer points, tourism +10 | golden age / Great Engineer | takes the vault; the AI rarely flies crews into the belt |
| 13 | TITAN_SEAS "The Seas of Titan" (invented; Huygens, Cassini, Dragonfly as history) | Transhuman | Abyss Colonization + owning a Space Colony - Titan Base | space maps only: a crewed vessel (all-terrain spacecraft) on a Methane Ocean plot on Titan | **Pennant of the Methane Seas**: +4 happy, +2 trade routes, +20 gold, +40 culture, +3 Great Merchant points, tourism +20 | golden age / Great Merchant | takes the pennant; the AI almost never goes there |
| 14 | OORT_CLOUD "To the Oort Cloud" (invented; the Voyager Golden Records as history) | Stellar | Fusion Spacecraft + owning a Space Colony - Deep Space | space maps only: a crewed spacecraft on an Oort Cloud plot in trans-Neptunian space, at the outer edge of the solar system | **The Golden Record**: +2 happy in every city of the empire, +60 culture, +20 percent culture, +4 Great Artist points, tourism +25 | golden age / Great Artist | takes the record; only crews sent on purpose get there |

AI choice values (`CvPlayerAI::AI_eventValue` 20615-21110):
* an unbuildable building is worth 300 x the speed's hammer percent;
* a great person is worth 200 x;
* a golden age is valued by `AI_calculateGoldenAgeValue` (based on population and golden-age length).

So AIs nearly always take the trophy. A human winner chooses freely; if they take the golden age or the great person,
that trophy never exists in that game.

### The space races open only on space maps

An opening trigger may not hold a city or plot, and every tech exists on every map. So the gate is an empire-wide
building count with no city recorded (`initTriggeredData` 20980-20996; `eBuilding` is only recorded when a city is
picked, 21205-21225). A civilization joins a space race only when it knows the tech and owns one copy of the race's
space colony core: `BUILDING_SPACE_COLONY_CISLUNAR`, `_TITAN_BASE` or `_DEEP_SPACE`.

* **Where they exist.** The cores are auto-built (`bAutoBuild`, Pepper2000) in cities of the matching space categories
  (CISLUNAR, TITANIC, SOLAR_SYSTEM). They exist on C2C_Sol and on the shipped "SM -" space maps, such as the player's
  Snofru Large02 map (review finding 3: the earlier "Sol map only" was wrong). On an Earth-only map no city can have
  them, so these three races never open.
* **Quest lines.** They say so: "Space maps only: the race opens for a civilization when it owns a Space Colony -
  Cislunar / Titan Base / Deep Space". The names are checked against the game's own text.
* **Goals on the shipped maps** (review scan):
  * All 32 shipped "SM -" space maps (and the UEM map) have Asteroid Surface plots, and Oort Cloud plots on
    trans-Neptunian space.
  * All but the five Snofru Duel maps have methane seas. On those five the Titan race can never close.
  * The Oort goal is FEATURE_OORT_CLOUD on TERRAIN_TRANSNEPTUNIAN_SPACE. On the player's map that is row 133 (108
    plots); the 108 Oort plots on the transtellar row 134 do not count, which the quest line's "in trans-Neptunian
    space" says.
* **Trophies.** They list every city map category (Earth and space), because the trophy goes to the winner's nearest
  city, which may be an orbital or Titan city. The grant itself does not test map categories
  (`CvCity::setHasBuilding` 14261-14290).

## Unit lines (rules in `gen_sr.py`, re-derived independently in `verify_sr.py`)

Every live unit (PrereqTech enabled, from core XML and every loaded module, incl. Cultures and Horizons) of the line
that can EVER enter a goal plot is listed, later members included, and nothing else. Print the lists with
`python gen_sr.py --units`. "Can enter" follows `CvUnit::canMoveInto` (5751-6101):
* the map categories of the plot's terrain must match the unit's;
* the unit's TerrainImpassableTypes block it, unless its TerrainPassableTech is an enabled tech;
* FeatureImpassableTypes work the same way;
* globally impassable features (FEATURE_ICE) need `bCanMoveImpassable`.

| line | rule | races (units listed) |
|---|---|---|
| ships | DOMAIN_SEA, combat wooden / steam / diesel / nuclear ships, submarine or trade, Earth map category, can enter one of the goal terrains | ROUND_LIBYA 99, THULE 109 (rafts and canoes can reach polar coasts), OPEN_OCEAN 80 |
| powered ships | ships of the steam, diesel, nuclear and submarine combats, plus trade ships from Steam Power (x62) on (Liberty Merchant, Cargo Ship, Oil Tanker) | AROUND_THE_WORLD 48 |
| submarines | combat SUBMARINE, enters FEATURE_ICE (all seven have bCanMoveImpassable) | NORTH_POLE 7 |
| explorers | DOMAIN_LAND, combat RECON or HUNTER (wanderer, scout, guide, explorer, adventurer, survey party, motorcycle, unmanned trike, lunar rover, the tracker / hunter / ranger / warden lines, cultural variants) | SOUTH_POLE 47 |
| climbers | explorers + UNIT_HZ_MOUNTAIN_INFANTRY, none with TERRAIN_PEAK impassable, entering one of the five cold terrains | EVEREST 48 (unchanged by the two added terrains) |
| aircraft | DOMAIN_AIR minus missiles, nukes (DOOM combat or ICBM / missile AI, i.e. the A-Bomb) and the barrage balloon, plus the Horizons Air Freighter | ORTEIG_PRIZE 31 |
| crew | DOMAIN_LAND space worker, trade, settler or entertainer units with a space map category, minus probes, satellites, captured asteroids / comets and mission rewards; must enter the goal terrain and the route around it (inner system / Titan / outer system), all-terrain for the methane sea | ASTEROID 24, TITAN_SEAS 15, OORT_CLOUD 22 |

## Design decisions and engine facts found on the way

1. **Peaks are a plot type, not a terrain, and the cold peaks need Taiga and Jagged.**
   * `CvPlot::isPeak` is `getPlotType() == PLOT_PEAK` (6541-6544). The plot keeps its climate terrain underneath, and
     TERRAIN_PEAK is only a stand-in used by building and unit rules (`isAsPeak` special cases).
   * An event trigger compares `getTerrainType()` (`CvPlot::canTrigger` 12034-12051), so TERRAIN_PEAK in
     TerrainsRequired would never match. The summit race uses `<iPlotType>0</iPlotType>` (live precedent at core line
     6266) plus five cold terrains: Taiga, Tundra, Permafrost, Ice and Jagged.
   * Review finding 2: the player's map (Snofru Large02, made with the World script) has 469 peaks and none on Tundra,
     Permafrost or Ice. The World script assigns terrain from its own climate model (`C2C_World.py` 4360-4460) and puts
     its cold mountains on Taiga and on Jagged, its "rocky cold" (4372, 4378); the generic generator has both too
     (`CvMapGeneratorUtil.py` 1049-1050). With them the player's map has 90 qualifying peaks.
   * It stays an expedition to the cold north.
2. **Water climates exist on every C2C map script.**
   * `placeC2CBonuses` (`Assets\Python\CvMapGeneratorUtil.py` 1612-1681, called by all 26 C2C map scripts) turns ocean
     next to coast into Sea. It gives water above 66.5 degrees latitude the Polar and below 23.5 degrees the Tropical
     variant.
   * The Deep Coast / Deep Sea / Trench terrains are placed by C2C_World only, so the goals list them as extras, never
     alone.
   * That is also why the deepest-point race (Trieste, 1960) was not used: trenches do not exist on most maps, and the
     live wonder Mission to Challenger Deep already tells the story.
3. **Ice.** TERRAIN_ICE is land, and any land unit can stand on it. FEATURE_ICE covers polar water and is `bImpassable`,
   so only units with `bCanMoveImpassable` enter it. So the North Pole race is a submarine race under the ice and the
   South Pole race an explorer race on land ice: the Arctic is an ocean, the Antarctic a continent.
4. **Required buildings must be active** (`CvCity::isActiveBuilding` 14239-14243), and replaced buildings do not count.
   * The Watchmaker's Shop needs Jewelry.
   * The airports need the Aircraft resource (made by the Factory (Aircraft) from Flight).
   * Replacement chains are listed: Airport -> Commercial Airport, Airfield -> Aerospace Complex, Supercomputer ->
     Optronic Supercomputer.
   * The Watchmaker's Shop's replacement, the Hypermarket, is deliberately not a clock: the Townclock never goes
     obsolete and keeps the Longitude goal open forever.
5. **A city race never searches plots** (review finding 5).
   * With `bPickCity` the DLL first picks ONE random city among those that pass the city test (all with value 0, so
     uniform: `CvPlayer.cpp` 22971-22999, `CvCity.cpp` 18494-18504). Only then does it search that city's plots, and
     it gives up for the turn if none fits (20956-20976, 21112-21116).
   * The old Longitude goal (clock city + a sea plot within three plots) could therefore be lost to a later rival.
   * Of the two fixes offered, I chose to drop the plot condition: any city with a Townclock or a working
     Watchmaker's Shop, Navigation known. The empire variant (bOwnPlot + sea terrains) would put the trophy into the
     city nearest a random owned sea plot, often not the clock city. The popup says "the clockmakers of %s2_city" won,
     so the trophy should stand where the clock is.
   * The quest line says "The city need not lie on the coast: its clockmakers send their timekeeper to the fleet."
6. **No race can expire.** No trigger has ObsoleteTechs, and nothing in a quest's data can disappear, so a race stays
   open until someone wins it. Races 2 and 11 are deliberately long (a city of a million; the chess machine opens
   with Computer Science and needs the Information Age).
7. **Rewards.** Every done trigger offers the same three kinds of choice:
   * the trophy (the AI's choice);
   * a golden age, the one choice that needs no city and can always be applied (rule 9);
   * a free great person of a fitting kind. Live precedent for FreeUnit great people: core events grant UNIT_PROPHET,
     UNIT_GREAT_SPY and UNIT_ARTIST.

   There is no gold (meaningless to the player's own economy), no research percent (no int32 risk on the capstone)
   and no culture burst (refused near the culture ceiling).
8. **Trophy strength** follows the same-era wonders of the live mod and of rounds 1-3: Great Pyramid, Plato's
   Academy, Notre Dame, Newton's College, Edison's Workshop, CERN; Horizons Kitty Hawk, Keroman Submarine Base,
   AlphaGo Match, Island One, Globe of Miranda. Each has one clear theme, two to five effects and one great-person
   type. Only the last trophy has an empire-wide effect (+2 happiness in every city, like Globe of Miranda).
9. **Texts.**
   * Quest lines are `Title[PARAGRAPH:1]Goal`, like the live TXT_KEY_EVENT_HORSE_WHISPERING_1, and state the goal
     exactly, with names as the game shows them. `verify_sr.py` checks the Everest terrains and the colony cores
     against the game's own text.
   * Placeholders: the done news has `%s1_civ_adjective` and `%s2_city` (the winner and the trophy city), the done
     popup `%s2_city`. Fail texts and quest lines have none (the DLL formats them without arguments).
   * Every opening popup and button is written to read right for a civilization that joins late or after the race is
     won: "the first to ... will be remembered", never "the race has begun". The world news has already told everyone
     who won, and `gen_sr.py` refuses the old phrases.

## Subjects: choices and overlap checks

Checked against all live GameText (core and modules), rounds 1-4 (`HZ\staging\*`) and `tools\hz_names.json`.
* **Not used because the live mod already has them as wonders:** the first circumnavigation (Magellan's Voyage), the
  Golden Spike, Sputnik, the deepest point (Mission to Challenger Deep; Horizons Challenger Expedition).
* **Not used because they belong to sagas:** Eratosthenes (SB Map), balloons / the Wrights / the Moon / Mars (SA
  Flight), telescopes (SA Stars), the genome and medicine (SB Healing), Zheng He and the Silk Road travellers (SB).
* **Kept with care:**
  * The South Pole race is the 1911 race. The live wonder Amundsen-Scott South Pole Station is the 1956 research
    station, and no trophy name repeats it.
  * The chess race (1997, Deep Blue) is a different match from the Horizons wonder AlphaGo Match (Go, 2016). Its pedia
    mentions the round-4 automaton of the 1770s in one clause.
  * The Titan race names Kraken Mare only in its pedia (FutureBuildings has a Kraken Mare Port).
  * The Longitude pedia shares one fact (Harrison's H4) with the round-1 Navigation Instrument Works pedia, which
    covers all instruments.
* **SA and SB** were sent this subject list on 2026-11-12, and both answered the same day: no overlap, keep all 14
  races. The only shared ground is mentioned in single sentences:
  * SB's Map chapter tells the Great Trigonometrical Survey that computed Peak XV as the highest mountain in 1852. The
    SR race is the 1953 ascent, and its pedia does not retell the survey.
  * SA's Flight chapter "Wings over Titan" is about flying in Titan's dense air. The SR race sails Titan's seas, and
    its pedia names the Dragonfly rotorcraft in one sentence only. SA moved that chapter's picture from the methane
    lakes to the dune fields, so the seas stay with this race.
* **Names.** None of SA's or SB's building Types or names collides with the 14 trophies, and all 14 trophy names are
  unused anywhere in the mod.
* **SG.** The round-5 guide page (batch SG, "Epics 2 - World Races") quotes the 14 quest lines word for word, so SG must
  be regenerated whenever a quest line in `gen_sr.py` changes. The review round changed five: Longitude, Everest and
  the three space races. SG's own sentences about how a race opens must also follow the new shape.

Tone: real people are named where accurate, and only the dead (the 1997 world champion is left unnamed). Every
expedition text names the peoples who lived there or taught the explorers: the peoples of the coasts in the Libya and
Thule stories, the Polynesian navigators, the Netsilik Inuit, Henson and the Inuit companions of Cook and Peary,
Tenzing Norgay and the mountain peoples, the islanders the ocean crossing finds. Scott's party's deaths are told in
one plain sentence.

## Old saves and the player's own game (corrected premise, review finding 1)

New triggers are active in existing saves (`CvGame::isEventActive` tests a saved list of inactive triggers).

**The player is not in the Ancient era.** That label is the game's average era. The player researches in the
Transhuman era (column ~111, about 3.25 million beakers a turn). The five AI civilizations are at columns 32-41
(Classical to Medieval). With the new shape each civilization joins only the races whose tech it knows:

* **First End Turn after loading.** The AIs act first and join Round Libya (Seafaring), and the furthest also Thule
  (Ship Building) and the City of a Million (City Planning). An AI applies OPEN at once, and its done trigger is tested
  later in the same `doEvents` pass. So an AI with a ship already on a tropical or polar plot wins that race on the
  spot.
* **The player's next turn.** One story popup for each race the player joins: all eleven Earth races, plus Footprints
  on an Asteroid if they own a Space Colony - Cislunar (they know Planetary Colonization). The quests go into the log
  as the player answers.
* **The turn after.** Done popups for the goals they already meet:
  * very likely: the City of a Million (cities average about 69 citizens), the Longitude Prize (any Townclock), the
    Chess Machine, the Orteig Prize, Around the World;
  * depending on where their units stand: the plot races, including the Summit, which is now winnable there (90
    qualifying peaks).
* **Races the AI won first.** The player's popup still tells the story, and the quest is simply not added.
* **Still open:** Titan (Abyss Colonization, x115) and the Oort cloud (Fusion Spacecraft, x126) open later.

In this game round 5 is a burst of popups in its first turns (sagas included); the paced experience belongs to a new
game. The review recommends telling the player so before installing.

## Performance

A plot race's done trigger searches every plot of the map, every turn, for each civilization that holds the quest
(`initTriggeredData` 21084-21092). The plot type, feature and terrain are compared before any unit loop (`CvPlot.cpp`
12002-12133), and NPC players skip `doEvents` (`CvPlayer.cpp` 3844).

* **On the player's map** (review note 8): 21,600 plots and six civilizations. With five plot races open that is about
  650,000 cheap tests, tens of milliseconds against a turn of about 17 seconds.
* **Fewer scans now.** With the new shape a civilization scans only for races it has joined. Since the Everest fix,
  that race can close on the player's map too, so its scan ends.
* **City races** only look at cities.

## Things I am not sure about

* **Ties** (corrected after review note 1). In this build each player's `doTurn`, and with it `doEvents`, runs at the
  start of that player's own turn (`setTurnActive` 12271-12276). In a single-player game the human answers a done popup
  within that turn, before any AI acts, and the first civilization in turn order that meets a goal wins. Two winners
  could only happen with simultaneous turns in multiplayer: the popup does not re-test the trigger
  (`CvDLLButtonPopup::launchEventPopup` 2332-2398). My earlier note that "the human's popup waits until their next turn
  while the AI wins at once" was wrong.
* **No opening news.** A civilization learns of a race when it joins it, from its own popup, or from the winner's news
  if it has met the winner. A civilization that never joined gets no fail text.
* **Newcomers after a win.** A civilization created after a race is won relies on some other player slot still holding
  that race's global DONE event (`initInGame` 558-590). Every slot gets it, used or not (`setEventOccured` 20714-20725),
  and dead civilizations keep their events. So only a game in which every other slot had been re-used since the win
  could let a newcomer win the race a second time - practically impossible.
* **No turn-0 issue.** My earlier note about races opening on game turn 0 was moot. `doEvents` runs only from
  `doTurn`, and `doTurn` only once elapsed turns are above 0 (12271), so a quest's trigger turn is never 0.
* **Explicit `<iCost>-1</iCost>` and no PrereqTech on the trophies.** The 14 validator warnings "no PrereqTech" are by
  design, as for round 4's memorials. The trophies show up in the pedia without a tech.
* **Units owned through capture or gifts** count even if their owner lacks the tech. No done trigger is tech-filtered
  except Longitude (Navigation), Around the World (Railroad) and the Chess Machine (Information Lifestyle).
* **Space race availability depends on the map.**
  * On the five Snofru Duel maps (no methane seas) the Titan race can never close, so civilizations that own a Titan
    Base keep its quest line.
  * On C2C_Sol the methane seas are one to three single plots placed only where all eight neighbours are Titan plots
    (`C2C_Sol.py` 466-484), so a very small Sol map might have none.
* **Hunters count as explorers** for the polar and summit races. The C2C hunter line are trackers and wilderness
  units, and include the Houndsman and the Siberian Tracker; the quest lines say so.
* **Facts phrased cautiously** (see also the fact check below):
  * whether Necho's voyage happened (told as Herodotus' story);
  * Rome's population ("usually named", "estimates differ widely");
  * the Cook and Peary claims (both doubted);
  * who stepped onto Everest's summit first (both men's own accounts).
* **Missing pictures.** As in earlier rounds, the 28 EventArt files and 14 icons must be painted before the module is
  switched on.
* **Nothing has been tested in the game by me.** The coordinator's harness run r5a (14:48, before the review changes)
  confirmed the delivery, winning and clearing of the old global shape. The new shape needs a re-run: every
  civilization should get its own story popup, and a civilization that learns a tech after the win should get the
  story only.

## Validator

```
python HZ\tools\hz_validate.py HZ\staging\SR
  files: 4  (BuildingInfo x1, EventInfo x1, EventTriggerInfo x1, TEXT x1)
  new buildings: 14 (WW 0, NW 0, regular 14); events: 70; triggers: 28; text keys: 168
  ERRORS: 38   WARNINGS: 14
    the 38 errors are all "unknown identifier UNIT_HZ_..." in UnitsRequired: installed Horizons units (dhow, longship,
    houndsman, survey party, mountain infantry, air freighter, freighters, tankers, seed ships, liners, Zero-G
    Acrobats) that hz_refs.json (built before Horizons was installed) does not know; the 14 warnings are the trophies'
    "no PrereqTech" (by design)

python HZ\tools\hz_validate.py HZ\staging\SR HZ\staging\UA HZ\staging\UN HZ\staging\OU HZ\staging\QP
  ERRORS: 1 (in UA: BUILDING_HZ_DUJIANGYAN of batch HC, not SR)   WARNINGS: 14   - SR itself: 0 errors

python HZ\tools\hz_validate.py HZ\staging
  files: 120 ... new buildings: 372; events: 703; triggers: 225; text keys: 3126
  ERRORS: 0   WARNINGS: 44   (SR 14 trophies + SA 12 + SB 12 + QZ 4, all "no PrereqTech"; LD 2 known leader names)

python HZ\staging\SR\_work\gen_sr.py          -> self-check OK
python HZ\staging\SR\_work\verify_sr.py       -> verify_sr: all checks passed
python HZ\staging\SR\_work\test_verify_sr.py  -> test_verify_sr: 21/21 cases behaved as expected
```
(Last run after the review fixes below, 2026-11-12.)

The coordinator's tools have been installing and removing a copy of SR in `Assets\Modules\Horizons` and
`Assets\XML\GameText\Modules\Horizons` (four `Horizons_SR_*` files). The review fixes changed all four files, so copy
them again from here. `verify_sr.py` ignores installed `Horizons_SR_*` files, so it works either way.

## Review fixes applied (2026-11-12)

Source: `HZ\staging\review_parts\R5_review.md` (findings 2, 3, 5 and 6; notes 1, 2 and 8; and finding 1's premise).

| item | what was done |
|---|---|
| finding 6 (design change, approved by the coordinator) | **The opener, OPEN and the quest are no longer global.** Each civilization joins when it learns the opening tech and sees the story popup (note 2: before, only the opener did), and each quest-log line carries the civilization's own trigger-data ID. The done trigger and the done events stay global with ClearEvents quest 100. OPEN -> AdditionalEvents quest 100 is kept, because it makes a late joiner safe. **The openers' world news is gone** (14 text keys fewer). **The opening popups and buttons are reworded** to read right for a late joiner ("the first to ... will be remembered"); buttons no longer say "let the race begin" or "enter the race". `verify_sr.py` checks the new shape, and `test_verify_sr.py` has 13 mutations against it. |
| finding 2 | **Everest goal: a Peak on Taiga, Tundra, Permafrost, Ice or Jagged terrain** (iPlotType 0 kept). The quest line reads "a summit in cold country: a Peak on Taiga, Tundra, Permafrost, Ice or Jagged terrain". `verify_sr.py` checks the five terrains and their names in the quest line. |
| finding 3 | **"Sol map only." -> "Space maps only: the race opens for a civilization when it owns a Space Colony - Cislunar / Titan Base / Deep Space."** The colony-core names are checked against the game text. Oort: "an Oort Cloud plot in trans-Neptunian space, at the outer edge of the solar system" (no "far corners"). Notes corrected. |
| finding 5 | **Longitude: the plot condition is dropped**; the reason for this choice is in decision 5 above. `verify_sr.py` refuses any race that combines bPickCity with a plot search. |
| note 1 | The tie analysis is corrected (Things I am not sure about), and `verify_sr.py` re-reads `setTurnActive`. |
| note 8 | The Performance section now uses the player's map. |
| finding 1 (premise) | "Old saves" is rewritten: the player researches in the Transhuman era; "Ancient" was the game's average era. |

## Fact check applied (2026-11-12)

Source: `HZ\staging\review_parts\R5_facts_SR.md` (web fact check: 0 MAJOR, 27 MINOR). All 27 rows are applied in
`gen_sr.py`, including the four optional rows 10, 16, 17 and 27; I found no sourced reason to keep any old wording.
Each row's corrected wording was taken word for word from the review. After regenerating, a one-off script confirmed
for every row that the new wording is in the generated text and the old wording is gone (27 of 27). It also confirmed
the text is still ASCII, with no percent sign (outside the two placeholders) and no angle brackets or ampersands. No
quest line changed in the fact check.

| row | text | what was done |
|---|---|---|
| 1 | Round Libya opening popup | the sailors' oath now quotes Herodotus only: "as they sailed round Libya the sun had stood on their right hand" (no "noon", no "far south") |
| 2 | Stele pedia | the report is Herodotus' words; the westward / south-of-the-equator explanation is now given as the historians' reasoning |
| 3 | Stele strategy | "the first great voyage" -> "a famous ancient voyage" |
| 4 | Golden Milestone pedia | no more "later Romans measured the empire's roads from it": now the symbolic starting point, with distances probably counted from the city gates |
| 5 | Golden Milestone pedia | "no count survives" -> no full count; only the grain and money recipients were counted |
| 6 | Golden Milestone pedia | "only fragments of its base remain" -> nothing certain survives; some fragments have long been thought to come from its base |
| 7 | Golden Milestone strategy | "the first great metropolis" -> "the first city of a million" |
| 8 | Thule opening popup | the short summer nights are now in "the far north", not at Thule by name |
| 9 | Gnomon pedia | the same: Thule six days' sail north near a frozen sea (Strabo); the short nights in the far north (Geminus) |
| 10 | Thule finish popup (optional, applied) | the sea "seemed neither land nor water nor air", as in Polybius / Strabo |
| 11 | Voyaging Canoe pedia (priority) | Polynesians were the first across the open EASTERN Pacific, "heirs to thousands of years of Austronesian seafaring" (Marianas c. 1500 BC, Lapita to Fiji, Tonga and Samoa) |
| 12 | Voyaging Canoe pedia | "almost certainly reached South America" -> "most scholars think" |
| 13 | Voyaging Canoe pedia (priority) | "before the age of the compass" removed: "one of the greatest feats of seafaring in history, made without any instruments at all" |
| 14 | Sea Watch pedia (priority) | the 1707 Scilly wreck no longer causes the 1714 Act: "urged on by the mathematicians William Whiston and Humphry Ditton" |
| 15 | Sea Watch pedia | Harrison "born in Yorkshire and raised in Lincolnshire" |
| 16 | Around the World opening popup (optional, applied) | the idea is now the reporter's own (Bly proposed the trip herself), not an editor's |
| 17 | Around the World finish popup (optional, applied) | "steamers across three oceans" (Atlantic, Indian, Pacific) |
| 18 | Gripsack pedia | Bisland's gap given by dates: reached New York on 30 January, after about seventy-six days |
| 19 | Ninety Degrees North pedia | Cook's two Inuit companions named, Ahwelah and Etukishook, as Peary's four already were |
| 20 | Everest finish popup | Tenzing is "a mountaineer born in the high valleys", not "a guide" |
| 21 | Summit Ice Axe pedia | "first climbed, as far as anyone can prove" (Mallory and Irvine, 1924, unknown) |
| 22 | Summit Ice Axe pedia | "At first ... ; in his autobiography of 1955 Tenzing wrote that Hillary had stepped onto it first" |
| 23 | Chessboard pedia | El Ajedrecista is "the first true chess-playing automaton" and played a single endgame, not "real chess" |
| 24 | Chessboard pedia (priority) | Turing's program written with David Champernowne, run by hand in 1952 because no computer could run it |
| 25 | Chessboard pedia | the champion had beaten "an earlier version of the machine" in 1996 |
| 26 | Asteroid Sample Vault pedia (priority) | "the oldest stones people have ever held" -> "as old as the solar system itself" (meteorites and the Ryugu / Bennu grains already are) |
| 27 | Golden Record pedia (optional, applied) | the cloud was first suggested by Ernst Opik in 1932 and named for Jan Oort, who revived the idea in 1950 |

One related line not in the review was also changed for consistency with row 20. The Everest opening button "Send
our best climbers, and hire the finest mountain guides." now reads "Send our best climbers, with the finest
mountaineers of the high valleys." It made the same "hired guide" point as the finish popup. The quest line's
"guides" is the game's Guide unit and stays.
