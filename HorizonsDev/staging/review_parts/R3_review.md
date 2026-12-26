# Round 3 "Orbitals" - adversarial review

Independent review of batches OH, OW, OP, OT, OU, OE and OG. Nothing was edited and the game was not launched.

**Count: BLOCKER 0, MAJOR 2, MINOR 12.**

## What was reviewed

* `HZ\staging\{OH,OW,OP,OT,OU,OE,OG}` as it stood at 03:56 on 2026-11-12. File times then: OE 02:28, OW 02:43,
  OP 02:44, OU 02:57, OT 03:04 / 03:10, OH 03:49, OG 03:50. The findings describe that state; the table below says
  what has changed since.
* `python tools\hz_validate.py staging`: ERRORS 0, WARNINGS 2 (both batch LD), at 03:52 and again at 04:04.
* In-game evidence is quoted from the coordinator's own scenario runs under `bench\out`: `r3a` (02:47), `r3final`
  (03:33) and `r3final2` (03:53, the first run with the OH files of 03:49).
* `Sources\` below means `HZ\engine\c2c\Sources\`.

## Status at 04:05

Fixes were going into staging while this file was being written. What I saw there at 04:05, checked against the files:

| finding | status |
|---|---|
| 1 liners and the food overflow | open; OU XML unchanged since 02:57 (`OU\_work\gen_ou.py` was touched at 04:02) |
| 2 Vocation Exchange | **open, with new evidence from `r3final2`** (see the finding). Its Citizen part is done: OH 04:02 leaves only +1 production per Citizen in Open Workshops |
| 3 food wonders | applied, OW 04:01 (500 and 250 per citizen, strategy text) - checked |
| 4 trade routes | the text clause is in (OH 04:02, OW 04:01); the look in the real game is still worth having |
| 5 population gate wording | OH strategies applied 04:02; OG page 2 and hint 3 still carry the old wording (OG last generated 03:50) |
| 6 hint 2 | open (OG) |
| 7 two event choices | applied, OE 04:01 (300 and 400) - checked |
| 8, 9 seed ships | open (OU) |
| 10 Heritage Trust | applied, OW 04:01 (15) - checked |
| 11 Bernal text | applied, OH 04:02 - checked |
| 12 book date | applied, OW 04:01 - checked |
| 13 names | "Habitat Council Hall" is in OH (04:02). OG still says "Habitat Assembly Hall" three times, one of them in the hand-written hint 6 (OG GameText 65). The tile improvement is unchanged |
| 14 guide pages | open (OG) |

---

## Findings

### 1. MAJOR - batch OU, plus one line of the engine - `UNIT_HZ_EMIGRANT_LINER`, `UNIT_HZ_EXODUS_FLEET` (Python blocks `HzLinerEmigrant`, `HzLinerExodus`)

**Liners can lift a city to any size, and from 1,028 citizens the engine's food arithmetic overflows: the city then
feeds itself and comes to rest near 1,500 citizens.**

Evidence

* No ceiling. `OU\Modules\Horizons\Horizons_OU_CIV4UnitInfos.xml` 488-503 and 587-602: `isPossible` tests owner,
  disorder / occupation and terrain, nothing else. `iPopulationBoost` goes straight to `changePopulation`
  (`Sources\CvOutcome.cpp` 1149-1151). `CvUnit::doOutcomeMission` (`CvUnit.cpp` 10497) asks `isPossible` again for
  every ship, so a whole stack can unload in one turn. `notes_OU.md` item 7 records "no cap".
* A city above its food ceiling shrinks slowly. `CvCity::changeFood` (`CvCity.cpp` 9767-9777) removes one citizen per
  growth threshold of deficit, and the threshold is 124 + 25 per citizen (`CvPlayer::getGrowthThreshold`,
  `CvPlayer.cpp` 24579; `GlobalDefines.xml` 410-415). Seen in the game: the two 300-citizen cities without hulls,
  about 10,800 food short and reset to 300 by the scenario each turn, lose exactly two citizens a turn once the
  opening anarchy is over (r3a "OC E" lines from turn 7 on, r3final from turn 9 on). A megacity lifted from 340 to
  450 (eats 42,139 against 23,559; r3final line 39) loses 1.6 citizens a turn; at 700 about 4.4.
* Every citizen pays, angry or not: production is 1,053 / 1,575 / 2,619 / 4,082 / 5,231 at 50 / 100 / 200 / 340 / 450
  citizens (r3final lines 35-39), 10.45 per citizen all the way, although 176 of the 450 are angry.
* The overflow. `CvCity::getFoodConsumedByPopulation` (`CvCity.cpp` 6016-6019) is

  `return getPopulationPlusProgress100(iExtra) * getFoodConsumedPerPopulation100() / 10000;`

  int times int: 100 P x (360 + 20 P). At P = 1,027 the product is 2,146,430,000 and still fits; at P = 1,028 it is
  2,150,576,000, above 2^31 - 1, and wraps to -2,144,391,296: the city "eats" -214,439 food. `foodDifference` becomes
  about +238,000, the city grows about nine citizens a turn by itself, and it settles near 1,497 citizens, where the
  wrapped product equals the food supply again (4,541,936,000 - 2^32 = 246,968,704, i.e. 24,697 food). The districts
  alone then give about 15,600 production: more than four megacities in one, for the rest of the game. (Under a
  governor that holds growth back while citizens are angry, `CvCity.cpp` 9784, the city does not grow further, but it
  never shrinks again either.)
* Price: 688 citizens from 340 is 69 Exodus Fleets, 1.38 million production, unloaded in one turn. Dear, but a late
  empire with a hundred Earth cities has it, and it works again for every megacity. Only a human can do it (the AI
  builds no liners). Nothing else in the round comes near 1,028: the largest natural size is about 450 to 500 and the
  events add 8 citizens at most.
* Below the overflow the liners are no bargain, so the fix can be simple: holding 450 instead of 340 costs about
  3,300 production a turn in ships and returns about 2,750 in yields.

Fix

* (a) OU, XML only. In both blocks, directly after the disorder test (after lines 496 and 595), add - with the same
  tab depth as the neighbouring lines, and 10 instead of 3 in the fleet's block:

  ```
  if city.foodConsumption(False, 3) > city.getYieldRate(0):
  	return False
  ```

  Both calls are bound (`Sources\CvPythonCityLoader.cpp` 92 and 228) and are what the bench scenario prints as "eats"
  and "food". A liner then cannot bring more people than the city can feed: it fills a young city and tops up a large
  one, which is where it is worth its price (see the note on growth at the end). The engine call slightly
  underestimates what the newcomers eat, so a city can end one shipload over its ceiling, never more; 1,028 is out
  of reach. Add to `TXT_KEY_UNIT_HZ_EMIGRANT_LINER_HELP` and `TXT_KEY_UNIT_HZ_EXODUS_FLEET_HELP` (OU GameText 45, 57),
  second bullet: "Not possible while that city is in disorder or occupied, or when it could not feed the newcomers,
  and not in cities on a planet, moon or asteroid". Re-run `py_check`.
  If lifting a city over its ceiling is wanted, use a flat limit instead:
  `if city.getPopulation() + 10 > 600: return False`.
* (b) Engine, next patch round, one line, identical results below 1,028 citizens:

  `return static_cast<int>(static_cast<int64_t>(getPopulationPlusProgress100(iExtra)) * getFoodConsumedPerPopulation100() / 10000);`

  With (a) alone the overflow stays in the engine but nothing can reach it.

### 2. MAJOR - batch OH (text also in OG) - `BUILDING_HZ_VOCATION_EXCHANGE`, and the Scientist / Merchant / Artist lines of `BUILDING_HZ_POSTHUMAN_GUILDS`: the governor's megacity is all Engineers

History: the three "citizens" buildings first paid per plain Citizen only, and a megacity has none (r3a line 318
"specialists 333 citizens 0"; r3final line 192 "specialists 327 citizens 0"). At 03:49 they received lines for working
Engineers, Scientists, Merchants and Artists. The game has now measured that change, and it shows which specialists a
megacity really has.

Evidence

* Same scenario, megacity of 340 at turn 10, before and after the 03:49 files (r3final line 192, r3final2 line 198):
  production 5,774 -> 6,103 (+329), research 5,723 -> 5,725 (+2), culture 2,728 -> 2,729 (+1), gold 3,567 -> 3,567
  (0); "specialists 327 citizens 0 free 4" in both. The only new lines were Engineer +1 production (Open Workshops)
  and Scientist +1 research, Merchant +1 gold, Artist +1 culture (Vocation Exchange). So about 329 of the city's
  specialists are Engineers, a handful at most are Scientists or Artists, and no Merchant is working.
* Why: the late Workforce civics make Engineers unlimited (`Assets\XML\Civilizations\CIV4CivicInfos.xml`,
  `SpecialistValids`: Automated, Hyperintelligent and Emulated Labor give Engineer only; Capitalist, Collectivist and
  Centralized give Scientist, Engineer, Merchant, Doctor; `CvCity::isSpecialistValid`, `Sources\CvCity.cpp`
  13889-13901). And the governor cannot see a city-local specialist bonus: `CvCityAI::AI_specialistValue`
  (`Sources\CvCityAI.cpp` 573, 579) reads the player-level `specialistYield` / `specialistCommerce`, which leave out
  every `LocalSpecialist...` change. It will not move anybody towards a specialist that a building here favours.
* So Open Workshops pays (+329 production) and the Guilds' Engineer line pays the same. The Vocation Exchange (7,655
  production) pays about 3 commerce in a city of 340, and its 16 slots stay empty like the other 140 named slots of
  the set. If every Scientist, Merchant and Artist slot of the whole set were filled (39, 37 and 31) its three lines
  would still give only 107.
* OG page 3 ("Three buildings make every one of them count ... with the Vocation Exchange every Scientist one more
  research, every Merchant one more gold and every Artist one more culture") describes people who are not there.

Fix: make the Vocation Exchange independent of what the governor assigns. In `OH\_work\gen_oh.py`, on its row, add
`cpp=[50, 50, 0, 0]` (half a gold and half a research per citizen: +170 and +170 at 340, growing with the city like
the districts), keep the slots, and keep or drop the three specialist lines. Posthuman Guilds can stay as it is (the
Engineer line is worth what Open Workshops is worth); if its promise for the other three should be felt, add
`cpp=[0, 50, 50, 0]`. Strategy text of the Vocation Exchange: "A little gold and research from every citizen, and
more specialist slots of four kinds." OG paragraph: "... Open Workshops and the Posthuman Guilds each give every
working Engineer one more production; the Vocation Exchange gives gold and research for every citizen and opens more
specialist posts."

The other half of this finding is done (OH 04:02): the plain-Citizen lines made a Citizen worth 5 production, 2
commerce, 1 gold, 2 research and 1 culture against an Engineer's 4 production, which only a player who switched the
governor off and re-assigned 300 people by hand could collect. Only +1 production per Citizen in Open Workshops is
left, which keeps a Citizen (2) below an Engineer (4).

### 3. MINOR - batch OW - `BUILDING_HZ_TSIOLKOVSKYS_GREENHOUSE`, `BUILDING_HZ_DYSON_TREE_GROVE`: food per citizen is worth two citizens

A city eats 3.6 P + 0.2 P^2, so k food per citizen raises its ceiling by k P / (0.4 P + 3.6). For k = 1 that is 2.2
citizens at 60, 2.3 at 100 and 2.4 at 340: the same at every size. The Greenhouse (World Wonder, 28,255;
`YieldPerPopChanges` 100/0/0, `Horizons_OW_CIV4BuildingInfos.xml` 202-206) adds 340 food to a megacity that eats
24,344; an ordinary Habitat Constellation adds 2,500 for 16,255. The Dyson Tree Grove's 50/0/0 (1006-1010) is worth
about one citizen. `notes_OW.md` ("still to check", item 3) asks whether the Greenhouse is too strong; it is the other
way round. Its strategy text (OW GameText 49: "A food wonder for orbital megacities: every citizen adds food, so
growth feeds itself") promises what the number cannot do.

Fix: Greenhouse food per citizen 100 -> 500 (about +11 citizens at any size; +1,700 food at 340), Dyson Tree Grove
50 -> 250 (about +6), and in the Greenhouse strategy replace "so growth feeds itself" by "which raises the size the
city can reach". If the numbers stay, change the two strategy texts to "a little food for every citizen".

### 4. MINOR, not checked in game - batches OH and OW - `BUILDING_HZ_INTER_HABITAT_EXCHANGE` (`iTradeRoutes` 1), `BUILDING_HZ_ALDRIN_CYCLERS` (`iTradeRoutes` 2, `iTradeRouteModifier` 25): trade routes need a link

`CvCity::updateTradeRoutes` (`Sources\CvCity.cpp` 15274) accepts only partner cities in the same plot group
(`IGNORE_PLOT_GROUP_FOR_TRADE_ROUTES` is 0, `Assets\XML\GlobalDefines.xml` 1648). The four open-space terrains are
land with no trade network of their own (`CvPlot::isNetworkTerrain`, `CvPlot.cpp` 5450-5462; no `bWater`, no
`TerrainTrade` tech), so an orbital city is a plot group of one until Orbital or Solar Trajectory routes join it to
another city. In an unlinked city the extra routes and the 25 percent pay nothing. The Cyclers' +1 route in every
city still pays on Earth. Nothing in the two logs shows this either way.

Fix: look at the trade list of one linked and one unlinked orbital city in the real game. If confirmed, add a clause
to the two strategy texts (OH GameText 229, OW GameText 73): "(an orbital city trades only with cities joined to it
by trajectory routes)".

### 5. MINOR - batches OH and OG - the population gate is not "asked once"

Keys: `TXT_KEY_BUILDING_HZ_HABITAT_CONSTELLATION_STRATEGY`, `..._HABITAT_BELT_STRATEGY`,
`..._SUNWARD_HABITAT_SHELL_STRATEGY` ("when construction begins", OH GameText 49, 61, 73);
`TXT_KEY_CONCEPT_HZ_ORBITAL_HULLS_PEDIA` ("is asked once, when construction starts" and three "when construction
starts" bullets, OG GameText 17); `TXT_KEY_HZ_ORBITAL_HINT_3` (OG GameText 53); `notes_OH.md` line 18.

`CvCity::canConstructInternal` evaluates the `ConstructCondition` whenever `bTestVisible` is false, including
`bContinue` (`Sources\CvCity.cpp` 3015-3041). `canContinueProduction` calls `canConstruct(type, true)` (3189-3196),
and every turn the production check drops any order that fails it (16317-16324). So the population must stay above
the line until the hull is finished; a city that falls back to the line while building loses the order (the work
done is kept). The other half is right: a finished hull never switches off (r3final line 33).

Fix: strategies: "... and the city must keep more than 100 people until the hull is finished" (160, 220). OG page 2:
"The population needed for the three largest hulls must be held until the hull is finished; if the city falls back
to the line while building, the hull leaves the queue and the work done is kept. A finished hull never switches off,
however far the city shrinks." and in the three bullets "while it is being built" for "when construction starts".
Hint 3: "The three largest habitat hulls need a minimum population only while they are being built. Once finished
they never switch off."

### 6. MINOR - batch OG - `TXT_KEY_HZ_ORBITAL_HINT_2`: health does not hold a city down

"An orbital city needs both chains to pass 300 citizens." In this engine a missing point of health costs one food
(`CvCity::foodConsumption`, `Sources\CvCity.cpp` 6021-6027); beyond that it only bars We Love the King Day and
feeds an event condition (1447, 18449). In game: 24,446 food eaten with the core alone against 24,344 with the OH
set at 340 citizens - exactly the 102 health that were missing (r3final lines 23 and 38). The whole 40 percent of the life-support chain is worth at most 136 food in a city that eats 24,000:
half a citizen. What the chain really buys is the removal of disease and pollution (+315 / +300 / +300 a turn
without it, -300 / -330 / -300 with it; r3final lines 140-141), which is how page 2 argues.

Fix: "A hull adds food and room; the life-support chain clears the disease and pollution that every citizen brings.
A city of 300 needs both (Civilopedia: Orbital 2)." For balance, note that a health percentage (Kalpana One 15,
Dyson Tree Grove 10) is worth next to nothing in a megacity; those wonders live on their other effects.

### 7. MINOR - batch OE - `EVENT_HZ_AXIS_FLYERS_1`, `EVENT_HZ_FLAWLESS_FIBER_2`: two choices nobody will take

* `EVENT_HZ_AXIS_FLYERS_1` (`Horizons_OE_CIV4EventInfos.xml` 250-259): 12,000 gold for +30 culture a turn on an Axial
  Park that makes 510 at 340 citizens - 400 turns to earn back - while choice 3 gives 5,000 culture at once for
  nothing.
* `EVENT_HZ_FLAWLESS_FIBER_2` (535-542): +40 research a turn on Freefall Institutes that make 680, against 8 percent
  of the current technology (tens of thousands of beakers in the Stellar era) or 16,000 to 24,000 gold.

The gold amounts of the batch were raised to megacity size; these two building bonuses were not. Both triggers fire
once per game, so a larger permanent bonus cannot pile up.

Fix: `iExtraCommerce` 30 -> 300 and 40 -> 400.

### 8. MINOR - batch OU - `UNIT_HZ_HABITAT_SEEDSHIP`: a ship built beyond Neptune cannot move

Its `TerrainImpassableTypes` list `TERRAIN_TRANSNEPTUNIAN_SPACE` and, unlike the Colony Ark and the Swarm Seeder, it
has no `TerrainPassableTech` for it (`Horizons_OU_CIV4UnitInfos.xml` 33-43 against 173-180). A city in
trans-Neptunian space with a Deep Space Docking Bay can train it; nothing in the city's training rules looks at the
unit's impassable terrains. The ship then stands on terrain it may not enter (`CvUnit::canEnterPlot`,
`Sources\CvUnit.cpp` 5821-5831), cannot leave the city and cannot found: 9,000 production lost. (Only with the game
option Max Units Per Tile does the engine move such a new unit to the nearest plot it may stand on, `CvCity.cpp`
15633-15637.)

Fix: give it the same entry as the other two (`TERRAIN_TRANSNEPTUNIAN_SPACE` / `TECH_SOLAR_ORDNANCE`) and leave its
Python terrain list alone, so that it may cross that space but still not found there. Help text (OU GameText 9):
"... (not on a planet, moon or asteroid, and not in Transneptunian Space, which it cannot enter before Solar
Ordnance)".

### 9. MINOR - batch OU - the three seed ships: the starting population is nearly decoration

`notes_OU.md` (item 1 of its open points) says the ships "replace many turns of growth and construction". For
construction that is true (11,310 / 25,520 / 37,075 production of buildings that are not free at the ship's own
technology). For growth it is not: growth takes several steps in one turn (`CvCity::changeFood`,
`Sources\CvCity.cpp` 9790-9802) and the thresholds (124 + 25 per citizen) are small beside the food of a new orbital
city - roughly 1,800 with the first ship's buildings and 4,500 to 7,000 or more with the other two. Reaching 6, 15
and 30 citizens from one costs 870, 4,011 and 13,746 food: about one, one and two turns. This is arithmetic from the
source; in both scenario runs the new cities sat in anarchy for the first turns, so the logs cannot show it. Once
Colony Arcology is known the Habitat Seedship therefore brings nothing but those five citizens (the notes say so),
and it has no obsoleting technology, so it stays on the build list.

Fix, optional: 20 / 50 / 100 citizens, still well below what the new cities can feed (roughly 85, 140 and 170 or
more), so that "starts with N population" means something; and give the Habitat Seedship
`<ObsoleteTech>TECH_COLONY_ARCOLOGY</ObsoleteTech>` (a live unit tag, 77 uses in `U_Land_CIV4UnitInfos.xml`; it
stops training, `Sources\CvPlayer.cpp` 6545), or say in its help text that the Colony Ark replaces it. Otherwise
leave it.

### 10. MINOR - batch OW - `BUILDING_HZ_ORBITAL_HERITAGE_TRUST`: the empire-wide effect is two culture per city

`GlobalBuildingExtraCommerces` gives 0/0/2/0 on `BUILDING_SPACE_COLONY_CISLUNAR` (`Horizons_OW_CIV4BuildingInfos.xml`
91): ten cislunar cities are 20 culture a turn, in an era when one megacity makes 2,700. It is a National Wonder that
needs two World Wonders (Skylab and Mir). The sister wonder Habitat Registry gives 8 gold and 6 research per core
over both kinds of core.

Fix: 2 -> 15 culture per cislunar core.

### 11. MINOR - batch OH - `TXT_KEY_BUILDING_HZ_BERNAL_SPHERE_PEDIA`: Bernal's sphere did not spin

"... a hollow sphere some ten miles across, spinning to give its inner equator weight and lit through windows by
mirrored sunlight" (OH GameText 9). Bernal's sphere of 1929 was an air-filled shell about ten miles across in which
twenty or thirty thousand people would live weightless. Spin, the windows and the mirrors belong to O'Neill's
redesign of 1975-76, which batch OW describes correctly under Island One.

Fix: "In 1929 the crystallographer John Desmond Bernal described a hollow sphere some ten miles across, filled with
air, in which twenty or thirty thousand people would live weightless: a permanent home in space. Gerard O'Neill's
study groups of 1975 shrank the idea to something a first generation could build and set it spinning - a sphere
about five hundred metres wide for ten thousand people, turning to give its equator weight, lit by mirrors through
windows near its poles, shielded by a shell of lunar slag, with rings of farms stacked at its ends. A sphere is the
cheapest shape for holding air, which is why most free cities begin as one."

### 12. MINOR - batch OW against OP and OH - `TXT_KEY_BUILDING_HZ_ISLAND_ONE_PEDIA`: one book, two dates

"The High Frontier (1977)" (OW GameText 57). `TXT_KEY_BONUS_HZ_ORBITAL_HARVEST_PEDIA` (OP GameText 17) says "in his
book The High Frontier in 1976" and the Axial Park (OH GameText 261) "as O'Neill promised in 1976". The book carries
a 1976 copyright and reached the shops in January 1977; 1976 is the usual citation.

Fix: "(1976)" in the Island One text.

### 13. MINOR, optional - batches OH and OT - two pairs of names that are easy to confuse

* "Cylinder Archipelago" (OH, third hull, a building) and "Habitat Archipelago" (OT, the grown tile improvement). The
  texts lean on both: "one of the large habitat hulls, from the Cylinder Archipelago onward" (Harvest Decks) and "a
  free specialist for every Habitat Archipelago inside its work radius" (Tether Commons).
* "Habitat Assembly Hall" (OH, civic) and "Zero-G Assembly Halls" (OH, work district; the Hull Standards Bureau needs
  the second).

Fix (display names only, Types unchanged): the tile improvement becomes "Habitat Flotilla"; the civic building becomes
"Habitat Council Hall". Then regenerate OG.

### 14. MINOR - batch OG - three small points in the guide pages

* Page 3, `TXT_KEY_CONCEPT_HZ_ORBITAL_DISTRICTS_PEDIA` (OG GameText 25): "Each of the four lines has three buildings,
  spread over the last three eras." The culture line has two Transhuman buildings (Sunward Promenade x110, Axial Park
  x113) and one Stellar. Fix: "... three buildings; the work, minds and market lines run through the last three
  eras, the culture line begins in the Transhuman era."
* Page 4, `TXT_KEY_CONCEPT_HZ_ORBITAL_FOUNDING_PEDIA` (OG GameText 33): "grows into Habitat Cluster while a city works
  it". Growth only counts once the next stage's technology is known: `CvPlot::doImprovementUpgrade` asks
  `canHaveImprovement(upgrade, team, false, true)` before it adds any progress (`Sources\CvPlot.cpp` 876-911, the tech
  test is at 2900). An outpost worked before Orbital Megastructures, or a cluster before Colony Arcology, stands
  still. Fix: "grows into Habitat Cluster while a city works it, once Orbital Megastructures is known" and "...
  Habitat Archipelago ..., once Colony Arcology is known".
* Page 1, `TXT_KEY_CONCEPT_HZ_ORBITAL_OVERVIEW_PEDIA` (OG GameText 9), optional: "enough for about 340 citizens, and
  450 at the very end" are ceilings that a city approaches slowly (note below). Fix: "a ceiling of about 340
  citizens, and 450 at the very end".

---

## Notes that are not findings

* **Growth towards the food ceiling is slow at the top.** With thresholds of 124 + 25 per citizen, a megacity with
  23,539 food gains 2.9 citizens a turn at 200, 1.6 at 250, 0.6 at 300, 0.24 at 320 and 0.07 at 330 (Normal speed):
  about 70 turns from 200 to 300 and more than a hundred more to 330. "340" is a ceiling, not the size a late city
  will show. The Migration Authority's growth bonus and the liners (with fix 1a) are the tools for the last stretch.
  Arithmetic from the source, consistent with the starvation rate seen in game; not itself measured.
* **Automated workers**, r3final lines 133-249: with three automated Nanoworkers the hand-placed Habitat Archipelago
  was gone after one turn, and in 24 turns they built ten solar arrays and seven arcology moons and not one habitat
  or mirror. That is what `notes_OT.md` predicts, and the player is told (Tether Commons strategy, OG page 4). For
  the AI, Tether Commons and Mirror Furnace Works are out of reach in practice.
* **Already corrected while this review ran** (do not chase): the seed ships' building lists no longer repeat what
  new cities get free (OU 02:57); OG page 3 on the culture line's prerequisites; the Mirror Swarm's 11 production on
  OG page 4; the Citizen-only design of the three "citizens" buildings (finding 2 covers what is left).

---

## Checked and found correct

Loading and reach

* Validator: 0 errors on the state reviewed. Display names of all seven batches against every English text of the
  installed mod and of the other staged batches: no clash. OG link targets and text keys: none unknown, none missing.
  No non-ASCII byte and no percent sign in the seven GameText files apart from the `%s1` / `%s2` placeholders of the
  event texts.
* Every building has somewhere to stand: map categories (`isMapCategory`, an orbital building also fits the
  small-body colonies), in-city prerequisites and their own categories, OR lists, terrain / feature / improvement
  prerequisites (`CvCity::canConstructInternal` 2567-3044, `isValidTerrainForBuildings` 20187-20329). r3final lines
  71-131 show each building outside OH buildable somewhere in the real game, the Earth, lunar, Martian and Titan
  receivers included.
* Technologies: all enabled. Orbital Megastructures implies Advanced Environmental Systems (the seed-ship outcome's
  own technology) and the technologies of all four buildings the Habitat Seedship hands over; Astroengineering
  implies Planet Cracking. Colony Arcology does not imply Asteroid Extraction, so the Colony Ark hands over a Cylinder
  Archipelago one step early - harmless.

Mechanics

* Order and scale of every list (food / production / commerce; gold / research / culture / espionage; hundredths in
  the per-citizen tags). In game: exactly +10.0 production per citizen from the three work districts, hull food
  15,190, happiness 40 percent + 39, health 40 percent + 13 (r3final 23-39); Topopolis +4,000 food, +1.5 and +2.5 per
  citizen (132); Beamed Power Mains +0.5 (116).
* `NewCityFree` (`CvPlayer::found`, `Sources\CvPlayer.cpp` 6401-6420) and the seed-ship lists (r3final 19, 59-63).
* `GlobalBuildingExtraCommerces`: the player-level store adds to every city that has the building and to later ones
  (`CvPlayer.cpp` 27335-27354, `CvCity.cpp` 4743), and event `BuildingExtraCommerces` add to the same store
  (`CvCity.cpp` 18766). The OW wonders and the OE events that touch the same buildings add up; nothing is
  overwritten. Transmitter times rectenna gold is multiplicative, as the text says (r3final 115), and bounded by the
  number of cities.
* `PrereqAmountBuildings` with and without `bForceNoPrereqScaling` (rectennas, depot and dome quarter against the
  downport, whose text says "each further downport needs more decks"). Requirements that hold all the time only
  where the text says so (Mains, Produce Market, Outfitting Dock; the Downport's power).
* Outcome missions: the Action's default kill consumes the ship; `isPossible` is asked again when the mission runs;
  every Python call used is bound; `getPlotCity` returns None without a city; all blocks are wrapped. The AI does not
  train seed ships in place of settlers (`CvPlayerAI.cpp` 10304) and has no use for liners.
* Merge files (four builds onto three workers; great-person names onto three units): lists are extended, not
  replaced (`CvUnitInfo.cpp` 5334, 5858-5868), `FormationType` restated.
* Tile improvements: where they may stand, growth and pillage chains, the mirror swarm outside borders, the Tether
  Commons count. Yields in game equal the XML sums plus the terrain's own 1 commerce (r3final 47-50).
* Events: all 18 triggers fire (r3final, the eighteen "OC H ... fired" lines); lasting effects only on triggers that
  fire once, except the population that the recurring newcomer event adds, which a city at its ceiling loses again; the two
  research-percent events retire with Stellar Engine; every trigger offers a choice that costs nothing; gold scales
  with game speed.

Texts

* OG numbers against the XML they are generated from; the 30 great-person names (no duplicate with installed or
  staged lists; real people, all dead); no name taken from fiction.
* Civilopedia facts checked and right: Potocnik / Noordung 1929, his age, the NASA translation of 1995; Tsiolkovsky
  1903 and "Beyond the Planet Earth" 1920, BIOS-3; O'Neill 1974, the 1975 Stanford study and the torus figures;
  Island One's size, spin and site; the Space Studies Institute 1977, Kolm, O'Neill's death in 1992; the 1977-1980
  satellite power study and its five gigawatts; Goldstone 1975; Skylab and Mir; Kalpana One; Aldrin's cyclers;
  IKAROS and LightSail 2; the liquid droplet radiator; Cole and Cox; Dyson's trees; Forward's statite; Odeillo.
