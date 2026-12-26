# Batch WI (round 8 "Crescendo") - sixteen tile improvements and three routes where the mod had gaps

Author `r8-wi`, 2026-11-14/15. Brief: `content\r8\AUTHOR_BRIEF_R8.md` (family World), guide section 12 item 3, themes
G01 (sea foraging and shore life) and G67 (shore and field improvements). Nothing outside `staging\WI` was written;
the game was not started. `SRC` = `HZ\engine\c2c\Sources`.

Everything is written by `_work\gen_wi.py` from ONE table in two modules: `_work\wi_numbers.py` (Types, technologies,
terrains, yields, rungs, builds, builders, art stand-ins, route values) and `_work\wi_texts.py` (names, pedias, route
help, art briefs). `python _work\gen_wi.py` rewrites every staged file; `python _work\verify_wi.py [--jitter]` checks
them against the table and the live game; `_work\ai_wi.py` is the worker-AI sweep (output `_work\ai_wi_out.txt`).
Helpers (read-only): `_work\live_index.py` (index of live improvements, builds, routes, units, terrains, techs, art
defines -> `live_index.json`; uses the round-7 probe loader), `_work\competitors.py` (live improvements per terrain and
their ladders), `_workule_wi.py` + `_work	echclosure.py` (the coordinator's rule, proved in every state of
knowledge), `_workld_imp_refs.py` (every live building that names an improvement).

## The coordinator's rule (2026-11-15) and how it is met

> A new improvement may be the worker AI's pick only on plots where no live improvement of that body and era is
> valid - never by outvaluing a live one that already stands (the player runs about 100 automated workers).

The first version made the five Stellar space improvements (and Shellfish Parks, Kelp Farm, Polar Station, Solar Fuel
Array) worth MORE than the live ladders, so automation would have rebuilt colony solar arrays, Mercury arrays, Jovian
lunar arcologies and sea mills. All values are now below the best live improvement wherever a live one is valid, and
the build gold is set so that an AI short of money cannot be pushed onto a WI improvement either. Proof, in every
state of knowledge the tech tree allows (not only column order): `_work\rule_wi.py` (run by `verify_wi.py`).

* How the AI decides (READ): `CvCityAI::AI_findBestImprovementForPlot` (`SRC\CvCityAI.cpp` 10111-10237) weighs every
  improvement the player can BUILD on the plot (`CvPlot::canBuildImprovement` 2858; `CvWorkerService::
  GetFastestBuildForImprovementType`; `CvPlayer::canBuild` 7630-7680: build tech known, build not obsolete, gold on
  hand >= cost, per-terrain build techs of `TerrainStructs`) at 10 food + 8 production + 6 commerce of the plot's total
  yield (nature + improvement + the team's rungs), keeps the highest (ties to the lower index = live content) and a
  worker replaces what stands only with something worth MORE (gain above 0, `CvUnitAI::AI_bestCityBuild`).
* What `rule_wi.py` checks, for each WI improvement, terrain and plot shape (flat / hills - live improvements with
  `bRequiresFlatlands` are not valid on hills): every state of knowledge = the technologies GUARANTEED by the WI
  improvement's technology plus any subset of its rungs (`_work\techclosure.py`: AND prerequisites all, OR
  prerequisites the intersection), each also widened by everything one live improvement needs. Violation if a live
  improvement could stand there worth less than the WI one while no surely buildable live improvement (a build with an
  ObsoleteTech is counted as gone) is worth more - or if the WI build costs less gold than the cheapest better live
  build. Any real state contains one of these states and has at least their live options and rungs, so this is the
  worst case. Result: **RULE PROBLEMS 0**. Smallest margins below the best live improvement: Shellfish Parks 48 / 50,
  Nori Farm 38 / 40, Kelp Farm 72 / 74 (each on the same technologies as the Sea Mill's rungs), Salt Pans 46 / 50,
  Solar Fuel Array 100 / 106 (desert hills, Modern Windmill), Regolith Brickworks 148 / 154 (Hydroponics without the
  Paraterraforming rung), Aerostat Habitat 124 / 132, Ice-Shell Borehole 104 / 114 (arcology before Colony Arcology),
  Replicator Mine 172 / 188, Dune Quarry 212 / 258.
* The player's game (`ai_wi_out.txt`, last table): with the best live improvement already standing (Sea Mills on all
  water, Modern Windmills on tundra / ice / desert, Vertical Farms on taiga, colony solar arrays on Mars and Venus,
  Mercury Solar Arrays, Jovian lunar arcologies), every WI improvement is worth less at every column from the end of
  the Transhuman era to Kardashev Ascension: automation keeps every live tile.
* **What the Swarm Collector Station needs** (READ, `Modules\Pepper2000\P2K_CIV4BuildingInfos.xml`,
  BUILDING_SWARM_COLLECTOR): technology Astroengineering, a space map category, and in `PrereqOrBuildings` one of nine
  BUILDINGS - BUILDING_CISLUNAR_SOLAR_ARRAY, _LUNAR_SOLAR_ARRAY, _MARTIAN_SOLAR_ARRAY, _VENUS_SOLAR_ARRAY,
  _VENUS_ORBITAL_SOLAR_ARRAY, _DEEP_SPACE_SOLAR_ARRAY_INNER_SOLAR_SYSTEM, _OUTER_SOLAR_SYSTEM, _TRANSNEPTUNIAN and
  BUILDING_OORT_CLOUD_SOLAR_ARRAY. It needs no improvement, no bonus and no tile. A scan of every live building file
  (`_work\bld_imp_refs.py`) finds 13 buildings that name an improvement at all (Boatyard, Marina, Yacht Club - fishing
  boats / whaling; Farm Supply; Geothermal Power Plant; parks and preserves; Teotihuacan; OT's Tether Commons and Mirror
  Furnace Works) and none of them names an improvement WI competes with; no building and no Python names a live space
  route. Even before the change no live building depended on a colony solar array, a Mercury array or an arcology
  tile - but they are the player's tiles, and they stay.

## Results of the checks

* `verify_wi.py --jitter`: **PROBLEMS 0** (table, staged files, builders, texts, names, art rows), `RULE PROBLEMS 0`
  (above), `AI PROBLEMS 0` (column sweep; 100 random research orders that respect prerequisites, every technology moved
  up to 4 columns: no plot rebuilt back and forth; the player's-game table: every live tile kept).
* `hz_validate.py staging\WI`: **ERRORS 6, WARNINGS 5 - all of them the tool not knowing routes** (accepted by the
  coordinator 2026-11-15; the tools engineer is told): the two files `Horizons_WI_CIV4RouteInfos.xml` and
  `Horizons_WI_CIV4RouteModelInfos.xml` are reported as "file name does not match any known kind; the game will not
  load it" (2 warnings), hence the three `ROUTE_HZ_*` Types are unknown to it (3 errors in the build file, 3 "link target
  does not exist" errors in the text file) and the three `TXT_KEY_ROUTE_HZ_*` keys look unreferenced (3 warnings). The
  game DOES load both kinds from a module folder: P2K's `P2K_CIV4RouteInfos.xml` and `P2K_CIV4RouteModelInfos.xml` are
  the only definitions of the live space routes and their map pieces (`CvXMLLoadUtilitySet.cpp` 1002). My checker
  covers the route files instead (values, tags identical to the live P2K routes, 70 map pieces each). Every other file
  (improvements, builds, art defines, unit merges, text) is clean.

## What is in the batch

| name | technology (era, live column) | valid on | yields added: base -> all rungs | rungs | build gold |
|---|---|---|---|---|---|
| Fish Weir | Construction (Classical, x36) | lake shore, lake, coast | 1/0/0 -> 1/0/0 | - | 10 |
| Salt Pans | Canal Systems (Classical, x39) | tropical coast | 0/1/2 -> 0/2/3 | Wireless Electricity 0/0/1; Weather Control 0/1/0 | 30 |
| Tide Mill | Engineering (Medieval, x44) | coast, polar coast | 0/1/0 -> 0/2/0 | Hydroelectricity 0/1/0 | 25 |
| Mussel Bouchots | Agricultural Tools (Medieval, x47) | coast, tropical coast | 1/0/1 | - (grows into Shellfish Parks: 20 turns, worked, Marine Biology known) | 20 |
| Shellfish Parks | Marine Biology (Industrial, x67) | coast, tropical coast | 1/0/2 -> 3/0/2 | Wireless Electricity 1/0/0; Weather Control 1/0/0 (pillages to Bouchots) | 60 |
| Nori Farm | Botany (Renaissance, x63) | deep coast, deep polar coast | 1/0/1 -> 1/0/3 | Food Preservation 0/0/1; Weather Control 0/0/1 (grows into Kelp Farm: 30 turns, worked, Gaia Ecology known) | 25 |
| Open-Ocean Kelp Farm | Gaia Ecology (Transhuman, x128) | coast, deep coast (+polar), sea (+polar) | 2/0/2 -> 2/1/3 | Weather Control 0/1/1 | 150 |
| Reindeer Herding Camp | Horse Collar (Medieval, x45) | tundra, permafrost, taiga | 1/0/1 -> 2/0/1 | Refrigeration 1/0/0 | 10 |
| Seal Hunting Camp | Spearfishing (Prehistoric, x11) | ice | 1/0/0 -> 1/0/1 | Commercial Whaling 0/0/1 | 5 |
| Polar Research Station | Scientific Expeditions (Renaissance, x64) | ice | 0/1/7 -> 0/1/11 | Ecology 0/0/2; Weather Control 0/0/2 | 60 |
| Solar Fuel Array | Artificial Photosynthesis (Transhuman, x123) | desert, dunes, salt flats, barren | 0/11/2 -> 0/12/3 | Weather Control 0/1/1 | 250 |
| Regolith Brickworks | Geosculpting (Stellar, x136) | Martian desert, Martian dunes - flat land only | 0/17/0 -> 0/41/10 | Stellar Engine 0/10/4; Kardashev Ascension 0/14/6 | 400 |
| Aerostat Habitat | Colony Arcology (Stellar, x136) | the three Venus terrains | 4/0/12 -> 12/0/34 | Ecosynthesis 1/0/2; Stellar Engine 3/0/8; Kardashev Ascension 4/0/12 | 500 |
| Replicator Mine | Planet Cracking (Stellar, x142) | Mercury | 0/20/0 -> 0/58/12 | Stellar Engine 0/16/4; Kardashev Ascension 0/22/8 | 700 |
| Ice-Shell Borehole | Astroecology (Stellar, x136) | Europa, Ganymede, Callisto, Enceladus, Triton | 6/1/4 -> 14/5/12 | Artificial Stars 8/4/8 | 500 |
| Organic Dune Quarry | Closed Economies (Stellar, x138) | Titan | 2/18/6 -> 6/26/14 | Artificial Stars 4/8/8 | 500 |

Types: `IMPROVEMENT_HZ_<key>`, `BUILD_HZ_<key>`, `ART_DEF_IMPROVEMENT_HZ_<key>` with the keys of `wi_numbers.py`
(FISH_WEIR, SALT_PANS, TIDE_MILL, MUSSEL_BOUCHOTS, SHELLFISH_PARKS, NORI_FARM, KELP_FARM, REINDEER_CAMP, SEAL_CAMP,
POLAR_STATION, SOLAR_FUEL_ARRAY, REGOLITH_BRICKWORKS, AEROSTAT_HABITAT, REPLICATOR_MINE, ICE_BOREHOLE, DUNE_QUARRY).
Every rung technology is live, enabled and not earlier than the improvement's own; no improvement repeats a technology;
no upgrade ever loses yield at any column (checked). Small city effects through `PropertyManipulators` (shape of the
live Forest Preserve / Offshore Platform, on the plot and its neighbours): Mussel Bouchots -2, Shellfish Parks -3, Nori
Farm -2, Kelp Farm -4 water pollution a turn (filter feeders and seaweed); Solar Fuel Array -3 air pollution a turn.

What the late WI tiles are for, now that the AI never prefers them: a player's choice of a different SHAPE of yield
where a live tile is balanced - the Brickworks and the Replicator Mine give more hammers than the colony / Mercury
arrays (0/17/2 against 0/13/15 on Mars; 0/20/2 against 0/16/10 on Mercury), the Dune Quarry more hammers than the
Jovian arcology (2/18/8 against 8/11/15), the Solar Fuel Array more hammers than the Modern Windmill (0/11/2 against
0/8/7) and it cleans the air, the Aerostat Habitat and the Borehole are food-and-commerce tiles; the Kelp Farm and the
Shellfish Parks clean the water.

| route | Type | technology | iValue | movement (flat) | yields | built by | map pieces copied from |
|---|---|---|---|---|---|---|---|
| Ballistic Hop Network | ROUTE_HZ_HOP_NETWORK | Launch Arcology (Stellar, x137) | 3 | 25 (25) | 1/1/2 | lunar worker, lunar bulldozer, Martian worker, Venus worker | ROUTE_PLANETARY_MAGLEV |
| Tether Relay Chain | ROUTE_HZ_TETHER_RELAY | Atomic Scale Engineering (Stellar, x138) | 4 | 40 (40) | 1/1/2 | cislunar worker | ROUTE_ORBITAL_TRAJECTORY |
| Propellant Depot Lane | ROUTE_HZ_DEPOT_LANE | Fusion Spacecraft (Stellar, x138) | 3 | 25 (25) | 1/1/2 | solar worker | ROUTE_SOLAR_TRAJECTORY |

Routes upgrade the live space route under them like any route upgrade (Road to Railroad); nothing in the game depends
on a route type (no building, no Python names one), so that is not a tear-up of anything a player built for a purpose.

Builds: one per improvement (every stage of a chain has its own, as all live chains do - the AI only weighs
improvements that have a build) and one per route; iTime 300-3500 (all below 10000). Route builds carry a `Help`
(shown under the action button, `CvDLLWidgetData.cpp` 3303) with the history, because `RouteInfo` has no Civilopedia.

Builders (33 merge entries in `zDepend_Horizons_WI_CIV4UnitInfos.xml`, each only `Type`, `Builds`, `FormationType`
restated with the live unit's own value; the checker confirms none of the 33 uses `CivilizationNames`,
`ExtraHoverText`, `iAttackCombatModifier` or `iDefenseCombatModifier`, the other tags a unit merge loses):
* sea builds -> UNIT_WORKBOAT_CLASSIC, _MIDDLE, _MODERN, UNIT_CONSTRUCT_SHIP and the culture boat UNIT_GONE_DAU (the
  base work boat and the Neanderthal boat carry only consumed prehistoric builds; the Classical boat exists from
  Sailing, x22, before the first sea build);
* Earth land builds (reindeer camp, seal camp, polar station) -> every live carrier of BUILD_MINE (incl. the culture
  workers of `Modules\Cultures` and the Megafauna work mammoth) plus UNIT_GATHERER and the three late workers that no
  longer carry Mine (WORKER_MODERN, CLONES, WORKER_ANDROID);
* Solar Fuel Array -> the carriers of BUILD_MODERN_WINDMILL / BUILD_SOLAR_PANELS;
* Mars -> UNIT_MARTIAN_WORKER (as the live Martian farm); Venus -> UNIT_VENUS_WORKER (as the live aerial farm);
  Mercury, ice moons, Titan -> UNIT_MAGSAIL_WORKER and UNIT_NANOWORKER (as the live Mercury and Jovian builds);
* routes -> the carriers of the route each one succeeds (planetary maglev, orbital trajectory, solar trajectory).
  No unit carries two of the new routes (checked), so no unit ever has to choose between two equal values.

Art: 16 improvement art defines, each on a model a live improvement art define already uses (checked); only buttons
are new. Stand-ins: Fish Weir, Nori Farm, Kelp Farm, Shellfish Parks = the fishing-boat nets (`Nets.nif`); Tide Mill =
the live water mill (`WaterMill.nif`); Salt Pans, Mussel Bouchots = `WaterWorked.nif`; Reindeer and Seal camps = the
hunting camp (`Camp.nif`); Polar Research Station = the radar (`Radar.nif`); Solar Fuel Array = the solar panels
(`soltown.nif`); Regolith Brickworks and Dune Quarry = the quarry; Aerostat Habitat = the condenser the live Venus aerial
farm uses; Replicator Mine = the core mine; Ice-Shell Borehole = the oil well. `art_WI.tsv`: 19 icons (`hz_impr_<name>`,
each also the button of its build; the routes' icon is also the route's button) and 4 `model` rows where nothing live is
honest (salt pans, mussel bouchots, shellfish parks, aerostat habitat). When a model exists, put it at
`staging\WI\Assets\art\Structures\Improvements\Horizons\hz_impr_<name>\hz_impr_<name>.nif` and set
`USE_NEW_MODELS = True` in `gen_wi.py`: the generator then points the define at it (only if the file exists).

## What AI workers and automated workers will do

The column sweep (`ai_wi_out.txt`, all techs of a column known, plain plot) - a WI improvement is the AI's pick only
before any live improvement is valid there, and the live one takes the plot when it comes (a live improvement
replacing a WI one is allowed by the rule):

| terrain | AI's improvement, column by column, with WI |
|---|---|
| lake shore / lake | Fish Weir x36 > live Sea Mill x87 |
| coast | Fish Weir x36 > Mussel Bouchots x47 > Shellfish Parks x67 (grown or built) > live Sea Mill x87 |
| tropical coast | Salt Pans x39 > Shellfish Parks x67 > live Sea Mill x87 |
| polar coast | Tide Mill x44 > live Sea Mill x87 |
| deep coast (+polar) | Nori Farm x63 > live Sea Mill x87 |
| tundra, permafrost | Reindeer Herding Camp x45 > live Factory x70 > (live sequence) |
| ice | Seal Hunting Camp x11 > Polar Research Station x64 > live Factory x70 > (live sequence) |
| sea, taiga, sunny wastes, Mars, Venus, Mercury, the moons, Titan | live content only (a live improvement is valid before the WI one; the WI one is a player's option) |

* So the Kelp Farm, the Solar Fuel Array and the five Stellar space improvements are never chosen by AI workers or
  automation; the AI gets the Kelp Farm only by growth of a Nori Farm that a city works (the Sea Mill replaces most
  nori farms at Ecology first). This is the coordinator's rule, and it overrides the brief's "valued so that the AI's
  workers choose it" for late content: the mod's live late ladders leave no free plot on any body.
* **Sea workers.** The AI trains sea workers only for unimproved water BONUSES (`CvCityAI::AI_neededSeaWorkers`
  6466-6493); a work boat improves bonuses first, then plots within 2 of where it stands (`CvUnitAI::AI_workerSeaMove`
  6718-6782, `AI_improveLocalPlot(2)`), then is scrapped in a city that needs none. AI coasts get the Classical to
  Industrial sea improvements opportunistically, as they get Sea Mills today.
* Hand-placed WI tiles under automation: a human's WI tile is replaced by the better live one unless the player sets
  "Automated Workers Leave Old Improvements" (`PLAYEROPTION_SAFE_AUTOMATION`) - the ordinary C2C behaviour.

## Routes: why these values (READ)

* `CvPlot::canBuild` (`SRC\CvPlot.cpp` 3382-3424; build map categories 3301): a route can be built only over a route of LOWER value; route builds
  have no map categories in this mod (no live BuildInfo uses `MapCategoryTypes`), so a space route stays in space only
  because its build sits on space-only workers - exactly as the P2K routes do. My builds sit on the workers of the
  live route they succeed, and the checker verifies that each new value is above every live route its builders carry
  (hop 3 > maglev 2 / lunar path 1; tether 4 > orbital trajectory 1; depot 3 > solar trajectory 2).
* The solar worker can also enter cislunar space, so it may lay a Depot Lane (3) there; the cislunar worker then
  upgrades it to a Tether Relay (4), and the solar worker can never build back over a 4 - no back-and-forth.
* `CvPlayer::getBestRoute` (`CvPlayer.cpp` 7771-7880) caches one best route per player per turn and falls back to a
  full search on every plot where the cached route is not buildable. Keeping every new value below the Earth routes
  (gravity train 10, jumplane 11) keeps the cache on the Earth route, so Earth plots - most of a 161-city empire - stay
  on the fast path; space plots already use the fallback today. Values above 11 would have pushed every Earth plot
  of every late player onto the slow path.
* AI per unit: `getBestRouteInternal(pPlot, bConnect, pBuilder)` with the unit as builder, so a space worker only
  weighs routes it can build.
* Saves: plots store improvement and route by class name with "allow missing" (`CvPlot.cpp` 10965-10966), so adding
  or removing this batch never breaks a save; a removed improvement or route simply disappears from the plot.

## Old games (the player's Transhuman save)

New improvements and routes appear in an existing game at once. Rungs are given to a team when it acquires the
technology (`CvTeam::processTech`, `CvTeam.cpp` 6095); for technologies already known, they are applied when the
player answers yes to C2C's "Should the modifiers be recalculated?" on loading after an asset change
(`CvTeam::recalculateModifiers` 7673 re-runs `processTech` for every known technology, 7767). Without it, improvements
built in that save start from their base yields. Nothing is taken away; nothing fires a popup.

## Decisions

* **Gaps covered** (ENGINE_FACTS_R8_WORLD Q4): sea Classical (Fish Weir, Salt Pans), Medieval (Tide Mill, Mussel
  Bouchots), Renaissance (Nori Farm), Industrial (Shellfish Parks), late (Kelp Farm, Transhuman); tundra and ice of
  their own (Reindeer camp, Seal camp, Polar station); late Earth (Solar Fuel Array, Transhuman); Mars, Venus,
  Mercury, the ice moons and Titan after the Transhuman era (five Stellar improvements); space routes after the
  Transhuman era (three Stellar routes, one per domain: planetary surfaces, cislunar space, the solar system).
* **Themes**: G01 (fish weir, seal hunting camp, shellfish), G67 (salt pans, fish weir, seaweed farm). Polder and
  rice-fish paddy (G67 examples) were not used: the brief's list for WI is the sea, the cold lands, late Earth and space.
* **Green terrain left to batch WT**: no WI improvement names TERRAIN_GREEN_MARS / GREEN_MOON (checked); Mars gets
  only its dry, flat desert and dunes, where neither the live Martian farm nor WT's green content goes.
  Settled with r8-wt (2026-11-15): WT makes no features (so nothing on Venus or the ice moons and nothing with
  `bNoImprovement` that could block the Aerostat Habitat or the Ice-Shell Borehole); WT's improvements list only the
  two green terrains; the Hop Network being buildable on green plots is fine (a route does not change which
  improvement the AI picks). WT recorded the WI Types in `staging\WT\notes_WT.md`.
* **Terrain lists follow the trade** where the AI allows it: salt pans on tropical coasts only (evaporation; the
  pedia says so), kelp on cool and open water, not tropical; the nori farm on the deep coast so that its upgrade into
  the kelp farm can happen everywhere it stands (checked: every stage's next stage is valid on all its terrains, and
  no upgrade ever loses yield at any column).
* **Technologies**: all live and enabled (no round-8 technology is needed, so the batch does not wait for the plan).
  Horse Collar for reindeer (harness and sledges; the Ohthere account of c. 890 is Medieval); Scientific Expeditions
  for the polar station (the age of expeditions; the pedia's history is the International Polar Year of 1882); Launch Arcology ("a mobile arcology that
  can land and launch") for the hop network; Atomic Scale Engineering (materials) for tethers; Fusion Spacecraft (the
  live pedia is VASIMR, which burns propellant) for depots; Planet Cracking ("exomining") for the replicator mine;
  Geosculpting for the brickworks; Colony Arcology for the aerostat habitat; Astroecology for the borehole; Closed
  Economies for Titan's feedstock.
* No live improvement or unit is changed except by the 33 unit merge entries; no improvement merge entry (so no
  PropertyManipulators to restate); no core file, no Python.

## Sources (pedias and route help; texts are paraphrase, no quotations)

* Fish weir: Wikipedia "Fishing weir" (Boylston Street Fishweir 3,700-5,200 years ago, Back Bay, Boston; Irish fish
  traps c. 8,000 years; Shimabara Peninsula about 160 stone tidal weirs up to 360 m by 1707); Magna Carta 1215,
  clause 33 ("All fish-weirs shall be removed from the Thames, the Medway, and throughout the whole of England, except
  on the sea coast" - paraphrased, not quoted).
* Salt pans: Wikipedia "Guerande" (salt marshes worked before the 9th century, fleur de sel); Exportadora de Sal,
  Ojo de Liebre lagoon at Guerrero Negro, Baja California Sur - the world's largest solar saltworks, about 7-9 million
  tonnes a year (Wikipedia and several reports; the pedia says "several million").
* Tide mill: Wikipedia "Tide mill" (Nendrum, Strangford Lough, c. 787, older mill c. 619; Basra 960; Domesday 1086;
  Woodbridge 1170; Rex Wailes 1938: 10 of 23 English tide mills working; mechanism).
* Bouchots: Ifremer glossary "Bouchot"; Connexion France and La Rochelle tourism pages (poles 4-7 m, 2-3 m above the
  bed, oak / pine; the Patrick Walton 1235 story at Esnandes, called a legend by all; bouchot culture in France since
  the 13th century per an Ifremer paper).
* Shellfish parks: Wikipedia "Oyster farming" (Roman culture 1st century BC; filtration 24-96 litres a day, Rice 2001);
  ICES 1954 special meeting bibliography (Coste's report of February 1858 on the French beds, his memoir on Lake
  Fusaro); New Zealand AJHR 1892 paper (Coste at Fusaro, stakes and fagots); ICSF article (Arcachon fishermen first
  to make spat collection pay).
* Nori: Wikipedia "Nori" (cultivated from the 1600s; sheets invented in Asakusa c. 1750; Hiroshige print of 1857 of
  Shinagawa nori farms); Wikipedia "Kathleen Mary Drew-Baker" (Nature 1949, Conchocelis; Mother of the Sea; Drew
  Festival at Uto every 14 April since 1953).
* Kelp farm: Ocean Atlas "Marine Biomass Energy", Mother Earth News brief, Dalhousie archive copy of Wilcox's 1977
  Naval Undersea Center report (Wilcox, ONR physicist; Ocean Food and Energy Farm; 1974 test farm moored 40 ft below
  the surface off San Clemente Island; 1,000-acre farm unit; Macrocystis pyrifera).
* Reindeer: Wikipedia "Ohthere of Halogaland" (c. 890, 600 tame reindeer, six decoys, Sami tribute, Old English
  Orosius).
* Seals: Wikipedia "Seal hunting" (Canadian Inuit at least 4,000 years; uses of ringed seal); University of Minnesota
  Duluth notes on the Netsilik films and a Nunavut aglu-hunting guide (breathing-hole hunting, dog, single hair
  indicator, long waits downwind).
* Polar station: Wikipedia "International Polar Year" (Weyprecht 1875, Neumayer; 11 nations, 12 Arctic + 2
  sub-Antarctic stations; 1932-33, 44 countries; IGY 1957-58).
* Solar fuel: Ciamician, "The Photochemistry of the Future", Science 36 (1912); Fujishima and Honda, Nature 238, 37-38
  (1972); Reece, Hamel, ... Nocera, Science, 4 November 2011 (wireless artificial leaf).
* Brickworks: Wan, Wendner, Cusatis, Construction and Building Materials (2016) (sulfur 50 / regolith 50, above 50 MPa);
  Chow, Chen, Zhong, Qiao, Scientific Reports (2017), UC San Diego release (no additives, no baking, iron oxide binder,
  "stronger than steel-reinforced concrete" as reported).
* Aerostat habitat: Landis, "Colonization of Venus", AIP Conf. Proc. 654, 1193 (2003); Wikipedia "Colonization of
  Venus" (about 1 atm and 0-50 C near 50 km; breathable air as lifting gas; HAVOC 2015).
* Replicator mine: Freitas and Gilbreath (eds.), Advanced Automation for Space Missions, NASA CP-2255 (1982), the 1980
  NASA/ASEE summer study at the University of Santa Clara; Armstrong and Sandberg, "Eternity in six hours", Acta
  Astronautica (2013) (self-replicating disassembly of Mercury within decades).
* Ice borehole: Wikipedia "Cryobot" and Stone Aerospace pages (Philberth brothers 1960s, Greenland; VALKYRIE tested on
  the Matanuska Glacier 2014 and 2015); Galileo magnetometer evidence for Europa's ocean (late 1990s) and Cassini's
  Enceladus plumes (2005) are standard mission results.
* Dune quarry: Lorenz et al., "The Sand Seas of Titan", Science (2006) (dune fields up to 1,500 x 200 km);
  Radebaugh et al., Icarus (2008) (dunes within 30 degrees of the equator, dark, mostly organic).
* Hop network: Astronomy.com and Wired on the 1969 Lunar Flying Vehicle contracts (Bell, North American Rockwell),
  dropped for the Lunar Roving Vehicle.
* Tether relay: Moravec's skyhook (1977); NASA technical report on MXER tethers (NTRS 20060047739: the Cislunar Tether
  Transport System of Forward and Hoyt, Tethers Unlimited, for NIAC - two Earth tethers and a lunar rotovator). The
  report's study year (1996) conflicts with NIAC's founding (1998), so the text gives no year.
* Depot lane: NASA paper NTRS 20110014399 (von Braun's Collier's articles of the 1950s with refuelling in orbit) and
  the 2009 Review of U.S. Human Spaceflight Plans Committee (Augustine), which examined propellant depots.

## Not sure about / for the coordinator

1. **Validator**: the 6 errors and 5 warnings are the tool not knowing RouteInfos / RouteModelInfos (accepted by the
   coordinator; Types come from `*_CIV4RouteInfos.xml`, `RouteModelInfo` entries carry `RouteType` and no `Type`).
2. **Looks**: three models on water stand on stand-ins (nets, water-worked boat); the aerostat habitat uses the
   condenser of the live aerial farm; models requested in `art_WI.tsv`. Route pieces reuse the live glowing lanes.
3. **Late WI tiles are player options only** (the rule): the Kelp Farm, the Solar Fuel Array and the five Stellar
   space improvements are never built by AI or automated workers. Their value to a player is a different shape of
   yield (more hammers, or food and commerce) and the pollution effects - see "What is in the batch".
4. **Tight margins on water** (2 points under the Sea Mill: Shellfish Parks, Nori Farm, Kelp Farm) are exact: their
   rungs sit on the same technologies as the Sea Mill's own (Wireless Electricity, Weather Control), so no research
   order opens a gap (rule_wi.py). A future change to the live Sea Mill ladder would need a re-run.
5. **Polar station era**: technology Scientific Expeditions (Renaissance) with the history of 1882 in the pedia.
6. **Facts to look at**: "Guerrero Negro ... several million tonnes" (figures in sources 7-9 million); the oyster
   filtration range (one secondary source).

## To test in the game (bench)

1. Load: no XML error from the seven files; `Xml_MissingTypes.log` clean; pedia shows 16 improvements with yields,
   rungs, "upgrades to ..." for bouchots and nori; the routes appear on the workers' buttons with their help text.
2. Work boats (Classical, Middle, Modern, Construct Ship, Gone Dau) list their live builds plus the seven new ones;
   land and space workers likewise; nothing else of the 33 units changes (moves, costs, Capture Asteroid action).
3. Validity: Fish Weir on a lake and a temperate coast, not on a tropical one; Salt Pans only on tropical coast; Kelp
   Farm on sea and deep coast, not tropical; Seal camp and Polar station only on ice; brickworks only on flat Martian
   desert and dunes.
4. Growth: bouchots worked with Marine Biology become Shellfish Parks after about 20 turns (Normal); nori with Gaia
   Ecology becomes a kelp farm after about 30; unworked ones do not grow.
5. Routes: a cislunar worker with Atomic Scale Engineering builds Tether Relay over Orbital Trajectory and over a Depot
   Lane; a solar worker builds Depot Lane over Solar Trajectory and never over a Tether Relay; a Martian worker builds
   the Hop Network over Planetary Maglev; Earth automated workers keep building Earth routes (turn time unchanged).
6. Water / air pollution drops near shellfish, seaweed and solar-fuel tiles.
7. **The rule, in the player's save**: with every WI technology known, automated workers on Mars, Venus, Mercury, the
   moons, the coasts, the ice and the deserts leave every colony solar array, Mercury array, Jovian arcology, Sea Mill
   and Modern Windmill standing for 20 turns (count the plots before and after); a hand-placed WI tile is replaced only
   by a better live one, and not at all with "Automated Workers Leave Old Improvements".

## Suggested loading-screen hints (not staged)

* Mussel bouchots grow into shellfish parks, and a nori farm into an open-ocean kelp farm - but only while a city
  works the tile and once the next stage's technology is known.
* Ice and tundra are no longer waste: a seal hunting camp or a reindeer herding camp feeds a polar city, and a polar
  research station brings commerce from the ice until industry reaches it.

## Files

`Modules\Horizons\Horizons_WI_CIV4ImprovementInfos.xml`, `Horizons_WI_CIV4BuildInfos.xml`, `Horizons_WI_CIV4RouteInfos.xml`,
`Horizons_WI_CIV4RouteModelInfos.xml`, `Horizons_WI_CIV4ArtDefines_Improvement.xml`, `zDepend_Horizons_WI_CIV4UnitInfos.xml`;
`XML\GameText\Modules\Horizons\Horizons_WI_CIV4GameText.xml`; `art_WI.tsv`; this file; `_work\` (generator `gen_wi.py`,
table `wi_numbers.py` + `wi_texts.py`, checker `verify_wi.py`, rule proof `rule_wi.py` + `techclosure.py`, AI sweep
`ai_wi.py` -> `ai_wi_out.txt`, helpers `live_index.py` -> `live_index.json`, `competitors.py`, `bld_imp_refs.py`). Revert = delete the seven XML files.
