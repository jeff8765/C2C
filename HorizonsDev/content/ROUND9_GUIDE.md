# Horizons, round 9 "Firmament" - guide for content authors

`<mod>` = `C:\Program Files (x86)\Steam\steamapps\common\Sid Meier's Civilization IV Beyond the Sword\Beyond the Sword\Mods\Caveman2Cosmos`,
`HZ` = `<mod>\HorizonsDev`, `R9` = `HZ\content\r9`. Rounds 1 to 8 of the pack are installed in the game. This guide
is binding; where it is silent, `ROUND3_GUIDE.md` (the orbital round) and then `ROUND8_GUIDE.md` sections 1.2, 1.3,
1.4, 14 and 15 apply.

## 1. The idea

Round 3 made orbital cities big: a free-flying habitat grows to about 340 citizens late in the Stellar era and 450
with the last technology, against 120 to 150 for a city on Earth. But a count of the live game on 2026-11-15
(`R9\research\coordinator\orb_compare_2026-11-15.py`) shows that an orbital city still has only half as much to
build as an Earth city in the last three eras:

| player-built buildings unlocked in | Earth city | cislunar orbital city | deep-space orbital city (open space) |
|---|---|---|---|
| Nanotech | 290 | 144 | 64 |
| Transhuman | 212 | 122 | 131 |
| Stellar | 208 | 107 | 130 |
| of all three: National / World Wonders | 76 / 101 | 19 / 35 | 15 / 43 |

Almost every late technology gives an orbital city something, but one building where Earth gets two or three. The
thin kinds: science (426 on Earth against about 120), defence, buildings that make trade goods (106 against 11 to
19), National Wonders, and the map itself (no resource can lie in open space; ten tile improvements against 68).

**Round 9 closes that gap: about 375 buildings for orbital cities** (305 ordinary buildings and National Wonders
dealt out by a slot plan so that every late technology gains one, 55 World Wonders, 14 buildings on new map
resources), **the first map resources of open space with their tile improvements, new trade goods made in orbit, and
one new idea: habitats take charters, more of them as they grow.** No new technologies, no events, no units, no Python in the batches.

**Breadth, not power.** The megacity is already the strongest city in the game. A round-9 building is a modest thing
in the style of the live ordinary space buildings (section 5); nothing in this round feeds people or scales with
them except where a section says so in so many words.

## 2. The setting (read `ROUND3_GUIDE.md` "The setting" and its tag table first)

* An **orbital building** lists exactly `MAPCATEGORY_CISLUNAR` and `MAPCATEGORY_SOLAR_SYSTEM`. That is the default
  for every slot. A near-Earth building lists `MAPCATEGORY_CISLUNAR` alone; a deep-space building
  `MAPCATEGORY_SOLAR_SYSTEM` alone (only where your section says so). Never `EARTH`, `LUNAR`, `MARTIAN`, `VENUSIAN`,
  `TITANIC` or `JOVIAN`; never a new colony core.
* Live technology columns today (after the two weaves): Nanotech `iGridX` 123-136 (cost columns 99-109), Transhuman
  137-149 (110-122), Stellar 150-164 (123-137). Cislunar habitats begin at the start of Nanotech, deep-space colonies
  at Deep Space Colonies (first Transhuman column) - so a Nanotech building for both categories is what a new
  deep-space colony builds first.
* What an orbital city can build today: `R9\orbital_buildings_now_r9.tsv` (628 buildings with Type, name, class,
  technology, categories, terrain and feature gates, source). Do not duplicate; build on it. Round 3's hulls, life
  support and districts (`ROUND3_GUIDE.md` "OH roster") are the megacity's skeleton and may be required in the city
  by your buildings (`PrereqInCityBuildings`), but never changed.
* `python HZ\content\r3\showb.py <TYPE or name fragment> ...` prints what a live building does (about 40 s).
  Look at five live ordinary space buildings of your era before you fix numbers.
* Names: `python R9\tools_wip\names_r9.py "<name>" [...]` searches every live Type and display name (rounds 1-8
  included, dead content too) and every staged round-9 batch. Use it for every name.

## 3. Batches

| code | name | what | size |
|---|---|---|---|
| BS | Instruments | observing science: telescopes, detectors, probes, surveys, navigation | 33 slots, 5 of them National Wonders |
| BL | Laboratories | experimental science: materials, life, minds, computing, archives of data | 34 slots, 5 NW |
| BM | Wardens | defence, rescue, policing, customs, hull safety, planetary defence | 33 slots, 5 NW |
| BI | Foundries | orbital industry and energy; trade goods made in orbit | 33 slots, 5 NW; up to 8 trade goods |
| BE | Harbours | trade, freight, finance, travel, tourism | 33 slots, 5 NW |
| BH | Commons | daily life: medicine, food culture, schools, sport, leisure | 33 slots, 5 NW |
| BC | Agora | arts, media, law, self-government, memory, great people | 34 slots, 5 NW |
| BG | Charters | eight habitat charters (not exclusive; gated by city size), each with a line of four buildings | 40 slots (8 + 32), no NW |
| BZ | Reaches | place-bound lines: near-Earth, sunward, the belt and the giants, the far dark | 32 slots, 5 NW |
| BR | Lodes | map resources of open space, their tile improvements, one building each | about 14 resources, 12 improvements, 14 buildings |
| BX | Wonders I | World Wonders of the Nanotech era | 16 |
| BY | Wonders II | World Wonders of the Transhuman era | 18 |
| BQ | Wonders III | World Wonders of the Stellar era | 21 |

Batches do not refer to each other's new Types. Everybody may refer to live content.

## 4. The slot plan (`R9\SLOTS_R9.tsv`) - batches BS BL BM BI BE BH BC BG BZ

One slot = one ordinary building or National Wonder on that technology. The file has one row per late technology:
its Type, name, era, live column `x`, `cost_col`, the batches holding a slot on it (`slots`; a batch named there
owes one building on that technology), what Earth and orbital cities get from it today (`earth_n`, `cis_n`,
`deep_n`, `orbital_now`, `earth_now`). `how` = `subject` (the technology's name matched your theme) or `fill` (dealt
to you to even out the columns).

* Fill every slot of yours with a building whose subject **honestly follows from the technology and belongs to your
  theme**. C2C ties buildings to technologies loosely (look at `earth_now`), but a reader of the pedia must see
  the link in one sentence.
* If a technology of yours has no honest subject in your theme, you may move that slot to another technology of the
  same era within three cost columns - at most six moves per batch, each listed in `notes_<B>.md` with the reason
  (target technologies with a low `cis_n` first). Never leave a slot empty without saying so.
* Do not repeat what `orbital_now` already shows on that technology.
* National Wonders (5 per batch, at least one per era): institutions one civilization has once - a directorate, a
  registry, a fleet academy, a great archive. They sit on your slots like any building.

## 5. Numbers (binding; the validator checks them)

**Shape.** As `ROUND3_GUIDE.md` "House rules for space content": `iHurryCostModifier` 10000; ordinary buildings
ratings 1/1/1/1 and `<iConquestProb>66`; National Wonders `<iMaxPlayerInstances>1`, `<bNeverCapture>1`, count and
materials ratings 0; World Wonders `<iMaxGlobalInstances>1`, `<iConquestProb>100`, `<iAsset>20`. Every building has
`<Strategy>` text, `Flavors`, `Advisor`, an icon request; wonders a `MovieDefineTag` and a splash request. Copy the
shape from `HZ\staging\OH` (round 3, the megacity buildings), `HZ\staging\OW` (space wonders) and `HZ\staging\DS`
(round 8, the newest conventions).

**Cost** = the mod's cost table at the technology's `cost_col` (`HZ\content\r8\cost_levels_r8.tsv`, columns
`rule_REG`, `rule_NW`, `rule_WW`; `cost_col` is in `SLOTS_R9.tsv`) - exactly, never the live column. A World Wonder
that is a megastructure may cost up to one and a half times `rule_WW` (round to a number ending in 55).

**Effects of one ordinary building** (a National Wonder may reach twice, a World Wonder four times these flat
values):

| | Nanotech | Transhuman | Stellar |
|---|---|---|---|
| flat commerce, all four kinds together (`CommerceChanges`) | up to 40 | up to 60 | up to 90 |
| flat production (`YieldChanges` second value) | up to 10 | up to 15 | up to 25 |
| happiness + health together | up to 4 | up to 5 | up to 5 |
| specialist slots | up to 2 | up to 2 | up to 2 |
| property sources (crime, disease, education, tourism, flammability, air / water pollution) | as live buildings of the era (about 10 to 35 a turn) | | |

* **Percent modifiers** (`CommerceModifiers`, `YieldModifiers`, great-people rate, military production and the
  like): an ordinary building has at most one, of at most 3 percent; a National Wonder at most 8; a World Wonder at
  most 15 in its city or 3 across the empire. `iMaintenanceModifier`: -5 / -10 / -15.
* **Food: none.** No round-9 building gives food (flat or per citizen) or keeps food, except BH (at most 120 food
  over the whole batch, no building more than 15), the Granary charter line of BG (at most 120 over the line), and
  BR's buildings (at most 10 each). The population ceilings measured in round 3 are meant to stay.
* **Per-citizen effects** (`YieldPerPopChanges`, `CommercePerPopChanges`, `iHappinessPercentPerPopulation`,
  `iHealthPercentPerPopulation`): forbidden, except: BG as its section says; BH two buildings with happiness and two
  with health of 2 percent per population; each wonder batch two World Wonders with one per-citizen commerce of at
  most 50 hundredths. They are judged in cities of 300 to 450 citizens.
* No free technologies, no free units, no golden ages, no population gifts, no `iGlobalPopulationChange`, no work
  radius, no extra trade routes beyond +1 (BE: 8 buildings; elsewhere wonders only), no effect on the Dyson Swarm
  count (`VictoryThresholds`) and none on the destinies' stations.
* A "big city" requirement is the ONE-TIME form (`ConstructCondition` with `ATTRIBUTE_POPULATION`, round-3 guide),
  never `iPrereqPopulation`.
* The test that decides: a megacity of 340 citizens with EVERY live building built, before and after the round.
  The round as a whole may add at most half of what the live late buildings of an orbital city add in research,
  gold and production, about as much in culture, happiness and health, and at most 15 citizens to the food ceiling
  (the sums: `R9\tools_wip\slots_check_r9.py` section 5 against `R9\research\coordinator\live_sums_r9.py`).

**Texts.** Tone and rules as round 8 (guide 1.2; `AGENT_RULES_R9.md` 9-12): true where history is claimed (who
proposed it, when - real engineers and published studies under their real names), sober hard science fiction where
it is not; Sol only; nothing from novels, films or games; ASCII only. Pedia 90-160 words for a real proposal, 60-110
for an extrapolated building; Strategy one or two sentences saying what it does and when to build it.

## 6. The batches

### 6.1 BS Instruments and BL Laboratories (science)

Space is where the great instruments go: long baselines, cold, vacuum, quiet. BS observes (interferometers,
occulters, radio arrays on the quiet side, gravitational-wave and neutrino detectors, sample-return and probe
programmes, sky surveys, timing and navigation). BL experiments (zero-gravity materials and crystals, closed-ecology
biology, medicine research, cryogenics, accelerators, minds and machines, data vaults). Main output research; a
third of each batch should do something else useful as well (a specialist slot, education, a little culture, great
people points up to 3). Great-people rate: at most six buildings per batch.

### 6.2 BM Wardens (defence and safety)

What keeps half a million people in a hull alive and unconquered: debris watch and sweepers, pressure and fire
brigades, rescue tugs, radiation storm warning, customs and quarantine docks, constabulary, arbitration of
collisions, militia, patrol docks, point defence, planetary-defence stations that also guard Earth. Main outputs
defence (`iDefense`, `iBombardDefense` as live space buildings), espionage, crime and flammability sources, and
experience for units trained in the city (`UnitCombatFreeExperiences`, `DomainFreeExperiences`: read
`HZ\content\r8\ENGINE_FACTS_R8_UNITS.md` sections 1-3 for the unit combats space units have; at most 3 experience per
building, at most eight such buildings). Round 8's Preparedness property: use its block
(`HZ\staging\YP\preparedness_block.md`) on up to six buildings ONLY if batch YP's notes say the property acts in
space cities; otherwise leave it and say so. Texts read like museum labels.

### 6.3 BI Foundries (industry, energy, trade goods)

What only orbit can make or makes best: vacuum metallurgy, fibre drawn in free fall, perfect crystals and bearings,
pharmaceuticals, solar furnaces, mirror and sail lofts, volatile refineries, tug and tanker works, antimatter and
fusion fuel plants. Main outputs production (inside the caps) and trade goods:

* Find the manufactured resources the mod already has that orbit could plausibly make (`BonusInfo` entries without
  map placement; `HZ\content\BONUS_NOTES.md` and round 3's batch `HZ\staging\OP` explain how a building makes a
  resource with `ExtraFreeBonuses` and how others use it). At least ten of your buildings make a LIVE resource.
* Up to eight NEW trade goods (`BONUS_HZ_<NAME>`, shape and rules exactly as batch OP; no map placement, no glyph
  unless OP's goods have one). Each new good is made by one or two of your buildings and used by at least two others
  of yours (as `PrereqBonuses`, a bonus health / happiness change, or a bonus production modifier of at most 5
  percent).

### 6.4 BE Harbours (trade and travel)

Ports, bonded stores, tanker roads, cycler terminals, sail liners, clearing houses, insurers of hulls and cargo,
assay offices, hostels and resorts, pilots' guilds, time and frequency services. Main output gold; eight buildings
may give +1 trade route; `iTradeRouteModifier` counts as a percent modifier (cap 3). Remember round 3's finding:
routes pay only in a city joined to others by trajectory routes - say so in the Strategy text of route buildings.

### 6.5 BH Commons (daily life) and BC Agora (culture and self-government)

BH: clinics and adaptation medicine, kitchens and markets of grown food, schools of every age, playing fields in
spin and free fall, baths, gardens, hostels for newcomers, funerals in space. Main outputs health, happiness (inside
the caps: happiness is what binds a megacity in the Nanotech and Transhuman eras), education and disease sources.
BC: theatres and orchestras in low gravity, studios, broadcasters, libraries, courts and councils, charters and
censuses, calendars and festivals of a place without seasons, memorials, the keeping of languages. Main outputs
culture, a little espionage defence and stability, great people (artists, statesmen: at most ten buildings with
great-people points, up to 3 each; National Wonders up to 6). Living faiths are not this round's subject: no
religious buildings.

### 6.6 BG Charters

A charter says what a part of the hull is FOR. A young habitat takes one; a megacity of hundreds of thousands has
room for several, and in the end for all eight (**the player's decision of 2026-11-15: charters are NOT exclusive**
- no `PrereqNotInCityBuildings` anywhere in this batch). What limits them is size: a charter and each step of its
line needs a bigger city. Eight charter buildings (ordinary, both orbital categories, early to middle Nanotech, each
on one of your Nanotech slots), **Types fixed**: `BUILDING_HZ_CHARTER_ACADEMY`, `_SHIPYARD`, `_GRANARY`,
`_FREE_PORT`, `_RETREAT`, `_BASTION`, `_FOUNDRY`, `_FORUM` (display names are yours, e.g. "Academy Charter").

* Each charter needs the city's first hull (`BUILDING_HZ_BERNAL_SPHERE`) in the city and, while it is being built,
  more than 30 citizens (the ONE-TIME form of section 5).
* Each charter has a line of four buildings that need it in the city (`PrereqInCityBuildings`; each step also needs
  the step before it): one more in Nanotech, one or two in Transhuman, one or two in Stellar (your slots: 16 / 12 /
  12). The steps carry one-time population gates of more than 40, 90, 160 and 240 citizens, so that a line unfolds
  as the city grows (ceilings measured in round 3: about 52 citizens at the end of Nanotech, 132 at the end of
  Transhuman, 334 late in Stellar) - a city of 340 can hold every line complete.
* What a charter is for: Academy research; Shipyard building ships and space units (`iMilitaryProductionModifier`,
  `iSpaceProductionModifier`, domain production); Granary food for the city and health; Free Port gold and one
  trade route; Retreat culture and happiness; Bastion defence and experience; Foundry production; Forum lower
  maintenance, espionage defence, stability.
* The round's only per-citizen yields live here: the charter itself may carry ONE per-citizen effect of at most 25
  hundredths of its own output (Granary: none - flat food instead), and the last building of each line a second one
  of at most 25. A city may hold all eight lines, so everything else obeys section 5 exactly like any other
  building; percent modifiers: up to 5 on a charter and on the last step of its line, 3 elsewhere.
* Give all eight comparable worth and comparable `Flavors` weight, so that the order in which a city takes them is
  a real choice while it is small.
* Texts: a charter is a civic act, not a machine - say who asked for it and what part of the habitat's life it
  set apart.

### 6.7 BZ Reaches (place-bound lines)

Four lines for where a habitat flies: **near-Earth** (10 buildings, `MAPCATEGORY_CISLUNAR` alone: geostationary
and Lagrange services, the lunar gateway trade, Earth watching and Earth-return freight); **sunward** (8,
`MAPCATEGORY_SOLAR_SYSTEM` with `PrereqOrTerrain` `TERRAIN_INNER_SOLAR_SYSTEM`); **the belt and the giants** (8,
`TERRAIN_OUTER_SOLAR_SYSTEM`); **the far dark** (6, `TERRAIN_TRANSNEPTUNIAN_SPACE`). `PrereqOrTerrain` tests the
plots a city can work, not its own plot (shape in the memory file `c2c-xml-validation-gotchas.md`; live examples in
`R9\orbital_buildings_now_r9.tsv`, column `terrain_gate`). Feature gates (`PrereqOrFeature`: `FEATURE_ASTEROIDS`,
`FEATURE_PLANETARY_RING`, `FEATURE_OORT_CLOUD`, `FEATURE_SEDNOID`, `FEATURE_SMALL_MOON`) may replace the terrain gate
on up to eight buildings. Deep-space colonies begin in the Transhuman era, so the near-Earth line takes most of your 14 Nanotech slots.
Each line tells what is different about living THERE (light, cold, distance from Earth,
time lag); its National Wonders are the place's great institutions.

### 6.8 BR Lodes (resources of open space) - works in two stages

Open and cislunar space carry no map resource today. Places and small bodies are the resources of space. Seeds (the
author checks each against the live game and may replace it): near Earth - Geostationary Arc, Lagrange Point,
Captured Near-Earth Asteroid, Derelict Field (salvage); inner system - Metallic Asteroid, Carbonaceous Asteroid,
a low-energy transfer crossing (the "Interplanetary Transport Network" of Lo and Ross); outer system - Trojan Swarm,
Centaur, Short-Period Comet; beyond Neptune - Scattered-Disc Ice Dwarf, the Sun's Gravitational Focus (550 AU),
Heliopause, an Interstellar Visitor.

* **Stage 1 (report, then end your turn):** `R9\BR_STAGE1.md` - what the engine and the maps need for a resource on
  `TERRAIN_ORBIT`, `TERRAIN_CISLUNAR_SPACE`, `TERRAIN_INNER_SOLAR_SYSTEM`, `TERRAIN_OUTER_SOLAR_SYSTEM`,
  `TERRAIN_TRANSNEPTUNIAN_SPACE` (read `HZ\content\r7\ENGINE_FACTS_R7_BONUS.md`, `HZ\content\r8\ENGINE_FACTS_R8_WORLD.md`,
  `HZ\content\BONUS_NOTES.md`, round 7's resource batch `HZ\staging\TR` with its notes, round 3's improvement batch
  `HZ\staging\OT` with `_work\ai_paths.py`, the map script `<mod>\PrivateMaps\C2C_Sol*.py`, and the "Prospectors"
  part of `<mod>\Assets\Python\...\HzTapestry.py` that places round 7's resources in a running game): placement on
  new maps, placement in the player's running game (their map is a WorldBuilder map), free font cells for glyphs,
  what a model needs, which live resources and features already sit on space terrain, the workers that can build in
  space; then the proposed list (resource, terrain, reveal technology, improvement, what it yields, its building),
  and every open question with your recommendation.
* **Stage 2 (after the coordinator's answer):** the batch - `BonusInfo`, improvements and builds (merge entries for
  the three space workers as batch OT), about 14 buildings (one per resource, needing it in the city's vicinity),
  `art_BR.tsv` with `glyph` and `model` requests, and `prospectors_BR.md` (what the round's Python must place where
  in a running game - you write the specification, not the Python).
* A resource is revealed by a late technology, never changes a tile's food by more than 1, and its improvement must
  not beat the habitat chain for the AI's workers unless that is meant (round-3 guide, last section).

### 6.9 BX, BY, BQ World Wonders

55 wonders for orbital cities: real megastructure and mission proposals first, extrapolations second. One wonder
per technology at most; prefer technologies whose `orb_wonders` in `R9\TECH_DEPTH_R9.tsv` is 0; spread over the
era's columns. Both orbital categories unless the thing can only be in one place (then a terrain gate as 6.7).
Two thirds of each batch are things in space that a habitat BUILDS (structures, observatories, yards, engines);
one third institutions and events of a spacefaring people (a census of all hulls, a first games, a common calendar).
Seeds, each to be verified and checked against `orbital_buildings_now_r9.tsv` and the names search (many famous
ones are already in the game - O'Neill cylinders, Stanford torus, Bernal sphere, Bishop ring, McKendree cylinder,
Clarke ring, skyhook, Dyson swarm, Matrioshka brain, star lifting, Ceres megasatellite, Tsiolkovsky's greenhouse):
Noordung's habitat wheel (1929), Oberth's space mirror (1929) and Ehricke's Lunetta and Soletta, von Braun's wheel
(1952), Glaser's solar power satellite (1968), O'Neill's Island One, Globus's Kalpana One, Cole's bubble world
(1964), Pearson's lunar elevator (1979), Birch's orbital ring (1982), Aldrin's cycler (1985), Lofstrom's launch
loop, Angel's sunshade at L1 (2006), Labeyrie's hypertelescope, the solar gravitational-lens mission (Eshleman 1979,
Maccone's FOCAL), Project Orion, Project Daedalus, Forward's laser sail and statite, Enzmann's starship, Dyson's
trees on comets, Green's magnetic shield for Mars at L1 (2017), Shkadov's thruster (1987), the Dyson-Harrop
satellite (2010), Gunkel's topopolis, Birch's supramundane shells. Effects: section 5 (four times the flat caps;
strong but local; two per batch may carry a per-citizen commerce). Every wonder gets a splash request.

## 7. Files, art, hand back

Files per batch as `ROUND8_GUIDE.md` 1.4: `HZ\staging\<B>\Modules\Horizons\Horizons_<B>_CIV4BuildingInfos.xml` (BI
also `..._CIV4BonusInfos.xml`; BR the kinds of batches TR and OT), `HZ\staging\<B>\XML\GameText\Modules\Horizons\
Horizons_<B>_CIV4GameText.xml`, `_work\gen_<b>.py` (ONE table holds every name, number and text; the XML is written
from it - never hand-edit the XML), `_work\verify_<b>.py` (your batch's own rules: slots, quotas, caps),
`art_<B>.tsv` (`ROUND8_GUIDE.md` 14: header `id  kind  subject  brief`; an `icon` for every building, a `splash`
for every wonder), `notes_<B>.md` (the table of what you made: name, class, technology, one-line effect; slot moves;
sources of every fact; doubts).

Validate with `python R9\tools_wip\validate_r9.py HZ\staging\<B>` until `ERRORS: 0`. If an error is plainly the
tool being wrong, say so in your notes and go on. Never run the game, the bench, `assemble.py`, `integrate.py` or
anything else of `HZ\tools`; round 8's tests own the game.

Hand back as `ROUND8_GUIDE.md` 15 and `R9\DECISIONS_R9.md`: your final text, at most ten lines, then end your turn.
