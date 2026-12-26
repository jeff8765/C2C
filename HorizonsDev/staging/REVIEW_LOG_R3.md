# Horizons round 3 "Orbitals" - review log

Each reviewer appends its own section. Append, never overwrite.

## Coordinator: changes made while the batches were written and tested (2026-11-12)

Every change was made in the batch's generator and the files regenerated. "Measured" means in the real game
(`bench\scenarios\orbitals_check.py`, runs `oh1`, `r3a`, `r3final`, `r3final2` under `bench\out`).

| batch | item | change | why |
|---|---|---|---|
| OH, OW | all population gates | `iPrereqPopulation` -> `ConstructCondition` with `Greater` on `ATTRIBUTE_POPULATION` | `iPrereqPopulation` is checked every turn (`CvCity::checkBuildings`) and switches a finished building off when the city shrinks; the condition is asked once, at construction. Measured: Habitat Belt stays active in a city shrunk to 40 |
| OH | Habitat Assembly Hall, Hull Warden Network, Habitat League Chamber | each removes 1 crime per citizen per turn | measured: the difficulty level adds 2.5 crime per citizen per turn at Noble (`CIV4HandicapInfo.xml`), 754 a turn in a city of 300 - no flat number keeps up |
| OH | Freefall Institutes, Swarm Academy | each adds 1 education per citizen per turn | same source: -1.5 education per citizen per turn at Noble |
| OH | Posthuman Guilds, then Open Workshops and Vocation Exchange | pay per named specialist (Engineer +1 production in Open Workshops; Scientist +1 research, Merchant +1 gold, Artist +1 culture in the Vocation Exchange; all four again in the Guilds) on top of the per-Citizen yields | measured: the city governor of a megacity of 340 used 327 named specialists, 17 tiles and no plain Citizen, so effects on `SPECIALIST_CITIZEN` alone did nothing. After the change the same city went from 5,774 to 6,103 production |
| OW | Orbital Migration Authority | modifiers for the two liners removed; the seed-ship modifier stays | liners are built on Earth; a city-local modifier in an orbital city could never apply |
| OW | Dyson Tree Grove | Citizen yields replaced by health worth 10 percent of population and +0.5 food per citizen | dead effect, see above |
| OW | The Topopolis | flat +4,000 food added (about one more hull's worth); per citizen now +1.5 production and +2.5 commerce | the flagship of the round, buildable from 250 citizens, has to move a city of that size (details in `OW\notes_OW.md`) |
| OW | Habitat Registry | 8 gold and 6 research per colony core (was 3 and 2) | too little for a National Wonder that needs four colony cores |
| OP | Phased-Array Power Transmitter | +1 gold to each of the four rectenna types per transmitter owned | the brief asked for a reason to build more than one transmitter; measured 1 gold with one, 3 with three |
| OP | Rectenna Farm | +25 production, the gold upkeep removed | set against the live Earth power plants (`OP\notes_OP.md`, "Rectenna Farm vs live power plants") |
| OP | Beamed Power Mains | +0.5 production per citizen (about 60-75 in an Earth city of 120-150; measured 43 -> 63 at 40 citizens) | sized so that the Earth end of the beam is worth building |
| OE | all 18 chains | amounts rescaled to megacity size (happiness and health 3-6, anger 4-10, census rewards, newcomers +2 / +8 / +6 citizens) | the first draft used numbers fit for a city of 20 |
| OU | seed ships | staged with the `--shift` table: 4 / 8 / 12 habitat buildings | with the plain table the cheapest ship gave less than the free buildings a normally founded city receives at the same tech |
| OT | Habitat Archipelago, Mirror Swarm | tech rungs re-cut by the author (19/3/18 and 0/29/15 before the last tech; end values unchanged) | the first draft made AI and automated workers tear down and rebuild tiles as techs arrived (`OT\_work\ai_paths.py` walks every research order) |
| OG | page "Orbital 3" | "Citizens and guilds" rewritten as "Specialists and guilds" | it said a large city has more people than specialist posts; in play nearly everyone is a specialist |

Engine (not content, `engine\apply_patches5.py`, variant `rebuilt5`): real population above 2.1 billion, 64-bit
tech-percent arithmetic, stray comma in the per-citizen help line.

### Known and left as it is

- On the worker AI's scale (10 food + 8 production + 6 commerce) a Space Solar Array scores higher than any habitat
  stage on a cislunar tile, so AI-run and automated workers may replace a hand-placed habitat. Measured: in two of
  three runs (`r3final`, `r3final2`) the top stage beside the megacity was replaced by an array on the first turn - by
  the author's reading because the city's build list still dated from before the tile was placed - and in the third
  (`r3final3`) the workers left every tile round that city alone for 24 turns. The dependable statements are the
  value order and that workers improve empty tiles first and replace existing improvements only when idle
  everywhere. Raising the habitat above the array would make the AI tear down arrays instead. The player option
  "Automated Workers Leave Old Improvements" protects hand-placed habitats; Tether Commons says so in its text.
  A cleaner test is described in `OT\notes_OT.md`.
- AI players never use seed ships or liners (the engine's AI does not use Python outcome missions). They still get
  the free starter buildings in new orbital cities, and they build districts and hulls themselves (measured: Zero-G
  Assembly Halls built and a Cylinder Archipelago started by AI-run cities within 40 turns).
- The first turn of the test scenario pays about 325,000 gold: nine one-time milestone events fire together because
  the scenario creates a late-game empire in one turn.

## Independent review (2026-11-12, full text in `review_parts\R3_review.md`)

Blockers 0, major 2, minor 12 in the file's final state (finding 2 was raised to major after run `r3final2`). All were
applied in the batch generators by the batch authors (OU, OW, OE, OT) or the coordinator (OH, OG); the tree validated
with 0 errors afterwards and was run in the game again (`bench\out\r3final3`, and `r3final4` after the last change).

| # | batch | finding | what was done |
|---|---|---|---|
| 1 | OU (+ engine) | MAJOR: liners had no ceiling; a stack could lift a city past 1,027 citizens, where the engine's food arithmetic (int x int) overflows and the city feeds itself | both liners now refuse a city that could not feed the newcomers (`foodConsumption(False, n) > getYieldRate(0)`), help texts say so. The engine overflow itself is NOT fixed: recorded in `README.md` with the one-line fix for the next engine round |
| 2 | OH, OG | with all three "citizens" buildings a plain Citizen out-produced an Engineer, but the city governor never assigns Citizens: 300 clicks would have bought about +2,000 a turn | Citizen yields removed except +1 production in Open Workshops; the three buildings pay per Engineer / Scientist / Merchant / Artist; texts and guide page follow. Second half (MAJOR): the governor's megacity is 338 Engineers and nobody else, so the Vocation Exchange (Scientist / Merchant / Artist) paid about 3 commerce. It now also gives half a gold and half a research per citizen (`CommercePerPopChanges` 50 / 50); measured at 340 citizens, ten turns in: gold 3,522 -> 3,733, research 5,847 -> 6,051 |
| 3 | OW | Tsiolkovsky's Greenhouse (+1 food per citizen) and Dyson Tree Grove (+0.5) were worth two citizens and one | 5 and 2.5 food per citizen (about +11 and +6 citizens at any size); strategy text corrected |
| 4 | OH, OW | extra trade routes pay only in an orbital city that is joined to others by trajectory routes | clause added to Inter-Habitat Exchange and Aldrin Cyclers; checked in the game run (see the run's "trade routes" lines) |
| 5 | OH, OG | the population gate of the three largest hulls is not asked once: the city must stay above the line until the hull is finished (a finished hull never switches off) | three strategy texts, guide page 2 and hint 3 reworded |
| 6 | OG | hint 2 said health holds a city down; in this engine a missing point of health costs one food and nothing else | hint reworded: the life-support chain is there for disease and pollution |
| 7 | OE | Axis Flyers choice 1 (+30 culture) and Flawless Fiber choice 2 (+40 research) were never worth taking | 300 and 400 |
| 8 | OU | a Habitat Seedship built beyond Neptune could not move | may cross that space with Solar Ordnance, still cannot found there |
| 9 | OU | starting population 6 / 15 / 30 was reached by natural growth in one to three turns | 20 / 50 / 100 |
| 10 | OW | Orbital Heritage Trust gave 2 culture per cislunar city | 15 |
| 11 | OH | Bernal's sphere of 1929 did not spin (pedia) | text corrected |
| 12 | OW | The High Frontier dated 1977 in one text and 1976 in two others | 1976 |
| 13 | OH, OT | names easy to confuse: "Cylinder Archipelago" (hull) / "Habitat Archipelago" (tile improvement); "Habitat Assembly Hall" / "Zero-G Assembly Halls" | display names only: the tile improvement is now "Habitat Flotilla", the civic building "Habitat Council Hall" (Types unchanged) |
| 14 | OG | culture line starts in the Transhuman era; improvement growth needs the next stage's technology; "340" is a ceiling | three sentences corrected |

Reviewer's notes that are not findings, kept here because they matter for balance: a megacity nears its food ceiling
slowly (2.9 citizens a turn at 200, 0.6 at 300, 0.07 at 330 on Normal speed), so 340 is a ceiling rather than the size
most cities will show; a health percentage is worth almost nothing in a megacity (Kalpana One, Dyson Tree Grove live on
their other effects); Tether Commons is out of the AI's reach before the last technology (the AI builds the top
habitat stage only then), while the Mirror Swarm is the AI's own choice on inner-system tiles from Photonic
Satellites until Artificial Planets, so Mirror Furnace Works is within its reach (author's correction).

## Catalogue cross-check (2026-11-12, `catalog\crosscheck.py` and a side-by-side reading of 26 buildings)

The builder of the catalogue page re-read every round-3 building from the XML and compared it with the game's own help
text and with the pack's texts: 64 buildings, 262 facts, no disagreement in any number. Three texts were wrong and are
corrected (generators changed, files regenerated, loaded in the game in run `r3final5`):

| batch | text | was | now |
|---|---|---|---|
| OW (and guide page "Orbital 5") | Ceres Megasatellite, strategy | "Needs a city within reach of Ceres" - the Sol map has no Ceres plot; the XML asks for asteroid surface within reach and a Habitat Constellation | "Needs a deep-space city with an asteroid's surface within its reach and a Habitat Constellation" |
| OG | guide page "Orbital 4" | "Open space yields nothing until it is improved" - the four open-space terrains yield one commerce | "Open space yields one commerce and nothing else until it is improved" |
| OH | Habitat Council Hall, strategy | "steadier loyalty" - `iRevIdxLocal` is read only by the Revolution scripts, which run only with the Revolutions game option | says so |

Left as they are: six strategy texts do not repeat a requirement that the game's help text shows (Noordung's Wheel,
Aldrin Cyclers, Bernal Academy, Harvest Downport, Rectenna Farm, Beamed Power Mains). Engine facts found on the way:
worker build time is multiplied by the `iBuildPercent` of the era the game STARTED in (140 for a Prehistoric start: 6 /
13 / 23 turns for the habitat builds with a 500-rate worker, not 4 / 9 / 16); `CvPlayer::found` gives the
`NewCityFree` buildings without asking for in-city prerequisites or power; the game writes no help line for
`NewCityFree` or for a building's `Bonus` requirement.
