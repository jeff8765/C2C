# Round 14 - interstellar content: what exists, what it would cost (r14-stars, 2026-12-05)

Read-only research for DECISIONS_R14 item 4. `<mod>` = the Caveman2Cosmos folder, `HZ` = `<mod>\HorizonsDev`,
`W` = `HZ\content\r14\research\_work_stars` (scripts and raw outputs). Tables beside this paper:
`dead_interstellar.tsv` (728 rows), `live_interstellar.tsv` (306 rows), `anchors_interstellar.tsv` (100 rows).
Scans read the live XML with a real parser (`W\scan.py`, `W\scan2.py`, `W\live_kw_b.py`), loaded modules only
(P2K_Multimaps_Test, zWIP, Alt_Timelines, Bad_Karma skipped: bLoad 0, `Assets\Modules\MLF_CIV4ModularLoadingControls.xml` 24-27, 48-50).

## 0. The short answer

1. **The game already has a slower-than-light interstellar programme, and it is large.** Rounds 6, 7, 8 and 11 put
   in it: the Voyage destiny (`VICTORY_HZ_VOYAGE`, 5 stations), 6 worldships + 6 seedships to 12 real stars that
   depart for good and leave a Departure Hall, the Worldship Yard, about 20 interstellar technologies (Interstellar
   Precursors, Generation Ships, Embryo Colonization, Interstellar Deceleration, Interstellar Laser Links ...),
   precursor wonders (Daedalus, Longshot, Starwisp, Medusa, Solar Gravitational Lens Telescope, Sailbeam Array, Oort
   Relay Chain, Interstellar Interceptor), Focal / Heliopause stations, 3 Voyage projects, about 40 report and
   letter events. 210 live Horizons items speak of other stars (section 1b). What it lacks: the voyage ENDS at
   departure. After the ship leaves nothing is tracked except one timer (Word of Landfall, 40 turns); no colony
   exists anywhere, nothing comes back, the AI takes no part.
2. **The disabled core content is mostly fantasy, not FTL alone.** Of the 119 disabled techs only about 11 are
   sober slower-than-light ideas; 17 are explicitly FTL (wormholes, folding space, tachyons, hyperspace), the rest
   is time travel, multiverses, deities, "simulation awareness", intergalactic empires. 374 buildings hang on them,
   and 359 of those ALSO need map categories no usable Sol plot has (Milky Way, Interstellar, or Plasma = the Sun);
   the 15 that could stand on Sol are wormholes and multiverses by name. Reopening it is the worst option
   (section 3, C).
3. **A map ring is possible but expensive and AI-blind** (new games only, map-script change, the AI never settles
   space, memory headroom ~0.8-1 GB). A ledger off the map (Option A) costs no plots, works in the running game and
   in a new game, and builds on what is live.
4. Recommendation material for the coordinator: Option A in its narrow form "A1 - finish the Voyage" (section 3).

## 1. What exists today

### 1a. Dead core content (the July 2026 redesign; `dead_interstellar.tsv`)

**The 119 disabled techs** (`<mod>\Assets\XML\Technologies\CIV4TechInfos.xml`, `<bDisable>1</bDisable>`, 130
`endgame-redesign` markers in the file; TECH_DUMMY is the 120th disabled tech and is not counted):

| era (XML) | columns (iGridX) | count | what they are (my reading of each tech's Civilopedia text, `W\dead_tech_class.txt`) |
|---|---|---|---|
| C2C_ERA_GALACTIC (shown "Stellar") | 124-136 | 15 | Interstellar Travel / Communication / Colonization / Trade, Xenodiplomacy, Forge Worlds, Advanced Seedships, Astroimperialism, Transtangible Neutrino Accelerators, Wormhole Communications, Wormhole Traversal, Galactic Federation, Neutrino Communications, Folding Space, Species Amalgamation |
| C2C_ERA_COSMIC | 137-147 | 51 | intergalactic travel and empire, galactiforming, dark-matter and dark-energy engineering, megawormholes, reactionless drive, zero-point energy, time travel, immortality, shapeshifting, "Fantasy Materials", luminal beings ... |
| C2C_ERA_TRANSCENDENT | 148-159 | 52 | multiverse, branes, time reversal, deities, spiritual realms, reality reprogramming, Alpha / Omega Point, Simulation Awareness ... |
| C2C_ERA_FUTURE | 160 | 1 | TECH_FUTURE_TECH "Simulation Analysis" |

Classification (regex over name + Civilopedia, then read by hand; `W\cls.py`):
- **explicit FTL in the text: 17** - Transtangible Neutrino Accelerators, Wormhole Communications, Wormhole
  Traversal, Folding Space, Time Travel, Space Creasing, Wormhole Hivemind, Megawormholes, Compact Wormholes, Pure
  Information Society, Spacetime Economics, Tachyon Communications, Hyperstructure Engineering, Euclidean 5D-Space
  Geometry, Endless Exploration, Hyperlanes, Universal Singularity.
- **fantasy / metaphysics / impossible physics: ~85** (time loops, multiverse, deities, simulation, reactionless
  drive, zero-point energy, "Quantum Ramjet" powered by vacuum fluctuations, intergalactic and intercluster
  travel, galactiforming).
- **aliens or fiction (break rule 7): Xenodiplomacy, Species Amalgamation ("lifeforms throughout the galaxy"),
  Galactic Federation (its pedia: "The United Federation of Planets is an interplanetary federal republic" - a TV
  name), Extreme Energy Weapons (pedia: the "Wave Motion Gun" of an anime), Endogenous Euclidean Propulsion (pedia
  cites the film "Flight of the Navigator").**
- **sober slower-than-light ideas: about 11** - Interstellar Travel, Interstellar Communication, Interstellar
  Colonization, Advanced Seedships, Neutrino Communications, Directed Panspermia, Applied Relativity, Exotic Stars,
  Cultural Longevity, Forge Worlds, Femtotechnology (speculative). Every one of these subjects is ALREADY covered by
  a live pack technology (Generation Ships, Embryo Colonization, Interstellar Laser Links, Founder Populations ...;
  section 1b).

**What hangs on them** (loaded content, gated by `PrereqTech` / `TechPrereq` / `TechTypes` / `TechReveal`, or with
`MapCategoryTypes` only outside the Sol map; `W\scan2.py`):

| kind | dead by tech only | dead by tech AND map | dead by map only (tech live) | total | source |
|---|---|---|---|---|---|
| buildings | 15 | 359 | 98 | 472 | 465 Pepper2000, 7 core |
| units | 7 | 13 | 3 | 23 | Pepper2000 |
| improvements + builds | 28 + 33 | - | - | 61 | Pepper2000 |
| bonuses | 15 | - | - | 15 | 13 core, 2 P2K |
| civics | 3 | - | - | 3 | core: Dematerialized, Interdimensional, Time Drafting |
| outcomes | 16 | - | - | 16 | 11 core, 5 P2K |
| terrains | - | - | 19 | 19 | P2K terrains with only off-Sol map categories (incl. TERRAIN_SUN, which IS on the Sol map but impassable) |

"Off-Sol" = every map category in INTERSTELLAR, GALACTIC, MILKY_WAY, UNIVERSAL, DISTANT, HYPERSPACE, PLASMA. The
98 map-only buildings have a LIVE tech but can never be placed (Interstellar Base - Super Earth, Interstellar Banks
Orbital, Interstellar Culture - x7, Hyades Star Cluster Colony, Gliese 163c / HD 85512b Colony ...; SURVEY_R6 347
counted 88 of the "Interstellar / Transtellar" family).

Not gating, inert: 168 trait research modifiers on dead techs, 152 building `ObsoleteTech` (= never obsolete), 53
TechCommerceChanges, 29 unit `TerrainPassableTechs`, 22 + 11 TechYieldChanges, 15 bonus `TechCityTrade`, 1 event
`ObsoleteTechs` (`W\ref_paths.txt`). Promotions: 212 `TechPrereq` references all point at TECH_DUMMY, none at the 119.

Notable dead names (all P2K unless said): units Worldship, Genetic / Alcubierre / Quantum Seedship, Hyperseedship,
Von Neumann Probe, Interstellar Probe, Interstellar Battlecruiser, Bracewell Probe, Worldship Defender, Interstellar
Invader; improvements Interstellar Colony, Interstellar Trading Post, Neutron Star Colony, Parallel Universe, Time
Manifold, Spiritual Realm, routes Wormhole / Megawormhole / Hyperlane; bonuses Warp Drives, Time Crystals,
Unobtainium, Personal Starcraft, Dark Matter; buildings "Interstellar <X>" x 111 (Warp Drive Factory, Time Police,
Xenoarcheologist, Wormhole Trading Post, Dyson Sphere, Topopolis ...), "Transtellar <X>" x 25, colonies named for
planets: **Gliese 581d Colony (planet refuted), Gliese 667Cc Colony, Kepler 186f Colony (still possibly a
candidate, 580 ly), Kepler 22b Colony (640 ly), Wolf 1061c Colony, Proxima Centauri b Colony** (truth notes in
`anchors_interstellar.tsv`), wonders Project Icarus and Project Persephone (map-dead, `MAPCATEGORY_INTERSTELLAR`).

**Map side.**
- Terrains for other systems exist in Pepper2000 (`Assets\Modules\Pepper2000\P2K_CIV4TerrainInfos.xml`):
  TRANSTELLAR_SPACE (map categories GALACTIC + INTERSTELLAR), RED_DWARF, SUN_LIKE_STAR, RED_GIANT, NEUTRON_STAR,
  NEBULA, STAR_CLUSTER, ORION_ARM, MILKY_WAY, GALACTIC_CORE, LOCAL_GROUP, VIRGO_SUPERCLUSTER, OBSERVABLE_UNIVERSE,
  INTERGALACTIC_VOID, DISTANT_COSMOS, plus HYPERSPACE / BRANESPACE / DISTANT_PAST / DISTANT_FUTURE. Exoplanet
  features exist too (SUPER_EARTH, HOT_JUPITER, OCEAN_PLANET, MINI_NEPTUNE, CARBON_PLANET, ROGUE_PLANET, BROWN_DWARF,
  WHITE_DWARF ...; `P2K_CIV4FeatureInfos.xml`). Map categories `MAPCATEGORY_INTERSTELLAR`, `_GALACTIC`, `_MILKY_WAY`,
  `_UNIVERSAL`, `_DISTANT`, `_HYPERSPACE` (`Assets\XML\Terrain\CIV4MapCategoryInfos.xml`); maps `MAP_NEARBY_STARS`
  ... `MAP_UNIVERSE` (`Assets\XML\GameInfo\CIV4MapInfo.xml`).
- The maps meant for them: `<mod>\PrivateMaps\Multimaps\MM_09_NEARBY_STARS` ... `MM_15_DISTANT_COSMOS.CivBeyondSwordWBSave`
  - C2C's "parallel maps", which initialise a second map only in debug mode (`HZ\content\r8\ENGINE_FACTS_R8_WORLD.md`
  135-137: `bDebug or plotsInitialized()`), i.e. not reachable in normal play; the August sweep called them cut
  (memory `civics-cleanup-round`: "multimaps 09-15 were cut").
- **C2C_Sol holds none of them.** Header: "There is no interstellar terrain" (`PrivateMaps\C2C_Sol.py` 12). Its
  outermost band `K_OORT` (beyond `R_OORT = 1.335` half-grid, line 117) is painted TERRAIN_TRANSNEPTUNIAN_SPACE
  (line 788), with FEATURE_OORT_CLOUD on it. Estimated Oort-band plots per size (pure geometry, giants' halos not
  subtracted, UNVERIFIED against a real map): Giant 164 x 164 about 180, Gigantic 176 x 176 about 196; trans-Neptunian
  band 896 / 1,052. The 26 other map scripts carry no space terrain (ENGINE_FACTS_R8_WORLD 133). The old WB map
  of the player's previous game had ~7,100 interstellar / galactic plots that no live content reached (same file 130).
- PLASMA is only on TERRAIN_SUN (impassable; `HZ\content\r6\SURVEY_R6.md` 344-346). 65 of the dead buildings
  require exactly MILKY_WAY + PLASMA: they were built for star plots of the cut multimaps.

### 1b. LIVE content that already reaches beyond Sol (`live_interstellar.tsv`)

Keyword search over the English text of every loaded entry (`W\live_kw_b.py`; interstellar, exoplanet, named
stars, worldship, seedship, lightsail, Oort, heliopause, gravitational lens, von Neumann, Golden Record ...),
entries dead by tech or map dropped, 25 name-only hits (a person called von Neumann or Barnard, a ramjet engine)
dropped by hand (`W\live_tsv.py` NOISE): 306 rows - Horizons 241 (210 really interstellar, 31 Sol-only mentions
such as Voyager flybys), core 32, P2K 32, FutureBuildings 1. By kind: 117 buildings, 41 Civilopedia concept pages,
38 event triggers, 36 techs, 19 units, 10 projects, 7 civics, 7 features, 6 events, 5 bonuses, 4 improvements, 4
missions, 1 victory.

**The Voyage destiny in full** (guide `HZ\content\ROUND8_GUIDE.md` 326-334, 379-385; Python
`<mod>\Assets\Python\Contrib\HzCrescendo.py` 46-47, 225-226, 266-272; data `HzCrescendoData.py` 16, 30-31, 88-101):

| # | Type | kind | condition |
|---|---|---|---|
| 1 | BUILDING_HZ_VOYAGE_CARTOGRAPHY "Institute of Stellar Cartography" | built National Wonder | tech Exo-Earth Imaging (col 148) + capstones LENS and WING |
| 2 | BUILDING_HZ_VOYAGE_PRECURSORS "Precursor Probe Program" | built NW | tech Interstellar Precursors (col 161) + station 1 |
| 3 | BUILDING_HZ_VOYAGE_FLEET_AWAY "The Fleet Is Away" | marker put in the capital by Python | team owns >= 4 different Departure Halls (`FLEET_NEEDED = 4`) |
| 4 | BUILDING_HZ_VOYAGE_LANDFALL "Word of Landfall" | marker | `LANDFALL_TURNS = 40` x game-speed percent / 100 turns after station 3 |
| 5 | BUILDING_HZ_VOYAGE_FINALE "Beacon of the Daughter Worlds" | finale World Wonder (`Horizons_DV_CIV4BuildingInfos.xml` 252-: iCost 150,000, tech Interstellar Laser Links col 169-170, golden age, +4 happy everywhere, 2 + 2 free great specialists) | stations 1-4; wins VICTORY_HZ_VOYAGE at the end of the turn; in Mastery games the Epilogue event `EVENTTRIGGER_HZ_DV_EPILOGUE` instead (ROUND8_GUIDE 315-324) |

Plus `BUILDING_HZ_VOYAGE_LONG_CONVERSATION` (event-only reward), road techs (TECH_HZ_INTERSTELLAR_PRECURSORS 161,
WORLDSHIP_SOCIETIES 168, INTERSTELLAR_LASER_LINKS 169, INTERSTELLAR_DECELERATION 171, EMBRYO_COLONIZATION 172),
projects PROJECT_HZ_DV_NEAR_STAR_CENSUS (162), DV_FOUNDERS_CHARTER (169), DV_LASER_NETWORK (170), chronicle events
EVENTTRIGGER_HZ_DV_PRECURSORS / FIRST_SEEDSHIP / LANDFALL / EPILOGUE.

**The ships.** `Assets\Modules\Horizons\Horizons_AX_CIV4UnitInfos.xml` (round 6, AX) and the DV seedships:
six worldships (Alpha Centauri, Barnard's Star, Epsilon Eridani, Ross 128, Tau Ceti, Teegarden's Star; cols
171-177, 16,000-66,000 hammers) and six seedships (Lalande 21185, GJ 1061, Luyten's Star, Wolf 1061, GJ 1002,
TRAPPIST-1; cols 172-178). Each: `iMaxGlobalInstances 1` (once per game, world-wide), needs the Worldship Yard
(NW, col 171, population > 120), map categories CISLUNAR + SOLAR_SYSTEM. Action Depart (`MISSION_HZ_DEPART` /
`OUTCOME_HZ_WORLDSHIP_DEPART`, embedded Python lines 66-130): in a yard city with >= 100 citizens left it removes
20-40 citizens, caps the food store, gives a happiness feast and 10,000-20,000 culture, puts the Departure Hall
(iCost -1, +1 happy +2 % research empire-wide) into the city, messages every other civ, and consumes the unit.
**The AI never uses them**: file header line 2 "Only the human player uses them (UNITAI_MERCHANT only:
AI_unitValue 0)"; outcome missions are never used by the AI in general (memory `c2c-outcome-mission-python`).
Consequence: **no AI can ever get The Fleet Is Away, so the Voyage victory is human-only.**

**After departure:** eight worldship letters (`EVENTTRIGGER_HZ_AX_*`: First Child, First Harvest, Heliopause,
Old Songs, Silence, Sun a Star, The Focus, The Vote) fire at least 12 x (rank + 1) turns after the first
departure (`Assets\Python\Contrib\HzAtlas.py` 70-80, 1156-1202). Nothing else: no per-ship state, no arrival per
ship, no colony, no yield coming back, no screen. Landfall is one empire-wide timer.

**Other live interstellar items (selection; all in `live_interstellar.tsv`):** wonders Project Daedalus (164),
Project Longshot (162), Starwisp (155), Medusa (164), Solar Gravitational Lens Telescope (173), Sailbeam Array
(160), Great Fresnel Lens (160), Rendezvous Laser Array (172), Oort Relay Chain (170), Interstellar Interceptor
(159, 'Oumuamua / Borisov), Nearby Stars Survey (172), The Golden Record (event-only), Heliopause Watch, TAU
Mission, Hypertelescope, Stellar Imager; improvements IMPROVEMENT_HZ_FOCAL_STATION (173), HZ_HELIOPAUSE_STATION
(162); bonuses Heliopause, Gravitational Focus, Lightsail Film; corporation Deep Space Shipwrights; civics Beyond
the Cradle (160), Generational Kinship (169); 12 AO report events (Proxima flyby, Barnard flyby, Alpha Cen A
starshades, Another Earth ...). Core: BUILDING_BREAKTHROUGH_STARSHOT (134), SETI Program, Starport, the Space Race
(PROJECT_SS_* "to Alpha Centauri", alive, ENGINE_FACTS_R8_ENDGAME 354-358). P2K live: BUILDING_INTERSTELLAR_PROBE,
Bracewell Probes, Kuiper Belt Interstellar Supply Base, Oort Cloud Base / Deuterium Mine / Hills Colony, Laser
StarWay, CIVIC_STARFARING (177), improvements INTERSTELLAR_BASE / INTERSTELLAR_RESEARCH_BASE (174 / 176 - live on
Sol plots despite the name).

Truth check of live texts (regex for refuted / disputed planets over all English text): the live pack names no
refuted planet; TXT_KEY_UNIT_HZ_WORLDSHIP_TAU_CETI_PEDIA says Tau Ceti's planets are "confirmed but disputed" in the
NASA archive while Wikipedia (rev. 2026-11-19) says "as of 2025 there remains no unambiguous evidence of planets" -
defensible, but a new text should say "candidate planets". Barnard's Star text already has the 2025 four-planet
result. Refuted names appear only in DEAD P2K buildings (Gliese 581d Colony).

### 1c. The last 25 columns (157-181) as they are now (`W\last25.txt`)

| cols | era | techs | what unlocks there (entries whose first prereq tech is in the column) |
|---|---|---|---|
| 157-166 | Transhuman | 75 | 450 buildings, 40 units, 14 projects, 19 civics; the interstellar road starts: Beamed Propulsion, Directed-Energy Deflection (160), Interstellar Precursors + Gossamer Structures (162), Nuclear Pulse Propulsion (164), Founder Populations + Spaceborn Childhood (166) |
| 167 | Stellar gateway | 1 | Galactic Lifestyle |
| 168-179 | Stellar | 79 | 652 buildings, 58 units, 14 projects, 41 civics; Worldship Societies 168, Laser Links 169, Fusion Spacecraft 170, Generation Ships 171, Embryo Colonization + Deceleration 172, Gravitational Lensing + Existential Security 173, ACNP + Hypertelescopes 175, Antimatter Rockets 176, Astroengineering 177, Stellar Husbandry + Artificial Stars 178, Stellar Engine 179 |
| 180 | - | 0 | empty column |
| 181 | capstone | 1 | Kardashev Ascension (iCost 6,000,000; Dyson Swarm Coordinator, 33 buildings) |

What a player does there: builds the space megacities' late chains (swarm, megastructures, terraforming of 16
bodies), walks one or more of five destinies (Swarm, Voyage, Garden, Concord, Chronicle) and the Great Filters,
and grinds the 6,000,000-iCost capstone (180 M beakers at Normal, ENGINE_FACTS_R8_ENDGAME 379-380 - about 32 x the
last ordinary tech). The interstellar thread is woven through 160-178 already. The player's running game is at
column 32: it reaches none of this before a new game.

## 2. What the engine and the pack's tools offer for "a place the player cannot walk to"

| system (where) | could carry | per-turn cost (measured where known) |
|---|---|---|
| Python markers / granted buildings (`HzCrescendo.py`, round 8 DA) | "ship arrived", "colony founded", "first report" as buildings in the capital with real effects; empire-wide effects via the building | one Python check per team per turn; Crescendo's own cost UNVERIFIED here (r8 bench target was < 50 ms, ENGINE_FACTS_R8_ENDGAME 719) |
| Outcome missions on units (`MISSION_HZ_DEPART`) | launch = consume ship, record departure | none per turn; **AI never uses them** |
| Paced story events (`hzAtlasStoryTurn`, `hzGrandeurStoryTurn`; rounds 5, 6, 11) | reports from each ship and colony, timed from its departure (the AX letters already do this) | negligible; pacer proved exact over 5,760 calls (`HZ\content\r11\BENCH_R11.md` 206-214) |
| Per-player Python pulse with a saved record (`HzGrandeur.py` "Ages of Glory", r11) | the ledger: ships under way (target, launch turn, speed, arrival turn), colonies and their stage, what they send back | 5.6 ms mean / 19.9 ms max per turn for all players (BENCH_R11 201-202) |
| Script data in the save | the ledger's storage | r13: ~4.9 bytes per stored character (`HZ\content\r13\BENCH_R13.md` 103) - a 12-ship ledger is a few KB |
| A Python screen (`HzHistory.py`, r12) | a "Daughter Worlds" tab: map of the near stars, ships with progress bars, colony pages | zero per turn; built when opened, dropped on close (`HZ\content\r12\research\UI_MAP_CHRONICLE.md` 345) |
| Projects (team / world; ENGINE_FACTS_R8_ENDGAME 4b) | launch campaigns, laser arrays, census; empire-wide effects only (happiness, health, commerce %, trade routes, tech share); `onProjectBuilt` Python hook | none; AI does build projects; no building prerequisites possible in XML |
| Property (`PROPERTY_HZ_PREPAREDNESS`, r8 YP) | an "outbound effort" pressure | the property solver runs every turn (cost of one more property UNVERIFIED) |
| Epoch states keyed to tech columns (`HzDeepTime.py`, r13, staged not installed) | staged eras of the programme; or run-time terrain change of far plots | plot change 0.02-0.05 ms in the DLL, 112-117 ms with the redraw (ROUND13_GUIDE 227-230) |
| Events granting buildings / techs / gold | a colony's gift: a tech share, a flat research grant, a culture burst | negligible; `iTechPercent` int32 trap (memory `c2c-event-authoring-gotchas`) |

## 3. The options, costed

Effort scale from earlier rounds: a "batch" = one coherent XML / Python / text set written by one author agent and
reviewed (round 8: 30-odd batches; DV and DA were one batch each). Costs below are my estimates on that scale.

### Option 0 - nothing interstellar; the far future gets more Sol content

- Effort: 0 extra (the volume round continues). Risk: none. Memory / turn: only what the volume adds.
- Running game / new game: n/a.
- No-FTL rule: kept. Dyson Swarm / Voyage untouched; the Voyage keeps its abrupt "the ship leaves" ending.
- Removal: nothing to remove. **Note:** the game is NOT without interstellar play today - it already has the
  Voyage, 12 ships and ~200 items (1b). Option 0 means "no MORE".

### Option A - "The Long Voyages": a programme off the map (ledger + screen + stories)

What it is: the departures stay as they are; each departure opens a LEDGER entry (Python record per player: ship,
target star, distance in light-years, cruise speed from the ship's real study - 0.01-0.12 c, launch turn, arrival
turn = distance / speed in years mapped onto game turns). While under way the ship writes letters (the AX pattern,
per ship); on arrival a marker building appears ("Landfall at Ross 128"), the colony passes through stages
(landfall -> foothold -> settlement -> daughter society) on later timers, and sends back what physics allows:
information only - research (a flat grant or a % on the Departure Hall), culture, stories, eventually a "message
from the daughter world" event at 2 x distance in years. New pieces: per-ship arrival markers (12), colony-stage
markers or one marker with Python-set effects, ~40 report events, 1-2 projects (laser link campaigns), a History
screen tab, a few precursor wonders where gaps exist (an Interstellar Probe-style 1000 AU mission; electric sail;
Project Hyperion as a design bureau), real target data from `anchors_interstellar.tsv`.

Two sizes:
- **A1 "Finish the Voyage"** (narrow): per-ship ledger + arrivals + reports + screen tab; no new techs beyond 0-3.
  About 3 batches (Python ledger like DA; events like AO / AX; screen tab like r12's History) + review = 4-6
  agents. Memory: a few hundred KB of XML / text, a few KB of save. Turn time: one pulse per player, the r11 class
  (5-20 ms).
- **A2 full programme** (the brief's A): + 8-15 techs woven into cols 160-179 (the tech-weave rule: existing techs
  must depend on them), + 10-20 buildings / wonders, + AI hooks. About 6-8 batches, 8-12 agents.

| criterion | A |
|---|---|
| running game | works: everything sits at cols 157-181 (the cut-off is col 34); a running game only meets it when it gets there. Python must tolerate a save that has departures from before the ledger existed (seed the ledger from existing Departure Halls - their build turns are readable, `HzAtlas._departureYear` 1156 does it already) |
| new game | works |
| AI | today the AI never departs (1b). A real fix needs either AI-side Python (on the AI's turn: if it owns the Yard and a ship, perform the Depart outcome for it - the AI never runs outcome missions itself) or a project-based launch the AI does build (projects are AI-buildable; a "Launch the <star> Fleet" world project could replace or mirror the unit). Without it the ledger is human-only, like the Voyage now |
| no-FTL | kept by construction: travel times from real studies, messages at light speed |
| beside the endings | feeds the Voyage destiny (Landfall becomes "first real arrival" instead of a flat 40-turn timer - a rule change in `HzCrescendo._ruleLandfall`, must stay backward compatible); Dyson Swarm untouched; in Mastery games only effects, no victory |
| risk | low-medium: Python on a live save (the r11 pattern is proven); text truth (planets' status changes - see anchors) |
| removal | delete the batch files + one Python module; markers become orphan building indices in saves (the round-8 / 11 rule: removal is save-breaking for games that have them, as every round) |

### Option B - "A second ring": nearby stars on the map

What it would take:
- **Map script** (`PrivateMaps\C2C_Sol.py`, ours): a new outer band or extra rows beyond the Oort band, painted
  with P2K's TRANSTELLAR_SPACE and RED_DWARF / SUN_LIKE_STAR discs + exoplanet features. The script's geometry is
  concentric in a square grid; the corners already hold the giants and the Oort band. A rectangular grid (e.g.
  164 x 200) or a wider square is needed. Limits: 216 x 216 crashes the exe (fixed buffer, `C2C_Sol.py` 65-67); 200 x 200
  played 23 turns starting at 3.0 GB; the start footprint does NOT follow plot count (Gigantic 176 also starts at
  3.0 GB; memory `sol-map-size-limit`). A new Giant Sol game: 2,944-2,948 MB at start, 3,100 MB in a long bench run,
  exe stops near 3,846 MB (ROUND13_GUIDE 237; `HZ\content\r13\SMOKE_R13.md` 44). So plots are affordable up to
  ~40,000, but every unit, city and building there grows the long-game footprint, already ~0.75 GB from the stop.
- **Scale is symbolic**: Neptune is ~30 AU, Proxima ~268,000 AU; on the map they would be a few dozen plots apart.
- **Movement**: a slower-than-light crossing must take many turns. Units move whole plots per turn; a 20-plot
  transtellar gap at 1 plot per turn = 20 turns. Either very slow one-way units or a sealed "in transit" state
  (outcome mission -> unit placed at arrival N turns later, Python).
- **New content**: terrains exist (P2K) but their art on our map and their yields are untested; space buildings
  key on map categories, so a city at Proxima needs INTERSTELLAR-category buildings - P2K has 457 buildings with
  only off-Sol categories (`dead_interstellar.tsv`, dead_by "map" or "tech+map"), but most texts are FTL / fantasy
  ("Warp Drive Factory", "Time Police") or name refuted planets - a new set must be written.
- **AI**: the AI does not settle space at all (`HZ\content\ROUND12_GUIDE.md` 32-33: "AI space settlement (its own
  round)"). Without an engine change only the human player would ever be there.
- **Running game: impossible** for new plots (the grid is fixed at map generation). A run-time variant B' exists:
  turn the ~180 Oort-band corner plots of an existing Giant map into a "near stars" region with `setTerrainType` (round
  13's tool, ~0.1 s per plot with the redraw = ~20 s once), but four corners of 45 plots each is a token.
- Effort: map script revision (DM-sized, with its proofs) + terrain / feature / yield batch + 20-40 buildings for
  far cities + transit Python + AI work (engine) = 6-10 batches, 10-15 agents, plus bench runs on new games;
  the engine part for AI settlement is its own round.
- Removal: map content cannot be removed from games that have it; uninstall means "new games only".
- Conflicts: DECISIONS_R14 2 says "no new system, no engine change, no map change" for round 14.
- Verdict (fact-based): highest cost, AI-blind, new-games-only, and the scale lie is visible on the map.

### Option C - "Reopen the old content"

What would come back if the 119 techs were re-enabled:
- 15 buildings placeable on Sol: Cislunar Wormhole to Earth, Micro-Wormhole, Galactic Port, Galactic Economy,
  Hyperspace Construction Firm, Intergalactic Capitol, Interstellar Broadcast Node, Interstellar Immigration Office,
  Interstellar Speedway, Multiverse City, Multiverse Steering, Multiversal Economy, Teraverse Portal + 2 "Effect"
  buildings - names that break the rule themselves (the August fixup sent Broadcast Node and Speedway back to dead
  on purpose); 7 units, 61 improvements / builds, 15 bonuses (Warp Drives, Time Crystals, Unobtainium ...), 3 civics.
- **359 buildings + 13 units stay dead anyway** (map categories off Sol) unless Option B is also built; then their
  texts (warp drives, time police, xenoarchaeology) need rewriting or deleting.
- **Tech screen**: 96 of the 119 dead techs sit on grid cells now used by live techs (the rounds 7 / 8 / 11 relayout;
  cols 124-160 hold 299 live Information / Nanotech / Transhuman techs - `W` check). Every reopened tech needs a new
  place and real prerequisites into the woven tree.
- **Undoing the July redesign**: the hide rule in `Assets\Python\Screens\Advisors\CvTechChooser.py` (`isHiddenTech`
  = disabled + era >= Galactic) and the Pedia era trim (`Pedia.py`) would show the techs again; 169 Sol entities
  and ~80 TechChange blocks were re-homed off these techs in July, 10 dead civics were salvaged under new names in
  August (memory `civics-cleanup-round`) - reopening the old techs would duplicate those. The August stranded
  sweep (`<!-- stranded-sweep -->`) removed dead AND-prerequisites from 6 live techs; reopening would need the
  fixpoint check of both AND and OR prerequisites again (memory `sol-endgame-redesign`: queuing a late tech is the
  only real test).
- **No-FTL / no-aliens rule**: 17 techs explicitly FTL, ~85 fantasy, 5 aliens or film / TV sources. At most ~11
  sober techs, each already covered by a live pack tech.
- State of the content: P2K-era XML with art that partly shares icons with FutureBuildings batches ("~53 orphan
  icons", icon clashes on resurrection - memory `civics-cleanup-round`); planet names partly false (Gliese 581d).
- Effort: large and mostly destructive work (relayout, prerequisite repair, text rewrite) for little usable
  content; risk: high (the August "unwinnable game" bug came from exactly this kind of change).
- Verdict (fact-based): worst value. If anything is taken from C, take NAMES as inspiration only (e.g. the
  neutrino-communication and directed-panspermia ideas), written fresh in Option A.

### Option D (added) - "Outbound Sol": interstellar as a horizon, not a destination

The far future's content points outward without leaving: the Oort cloud and the solar-lens focus as real places
on the current map (the Oort band exists; `IMPROVEMENT_HZ_FOCAL_STATION` exists), interstellar-object intercepts,
the heliopause, the stellar engine (Shkadov) that moves the whole Solar System - all Sol content. This is Option 0
with an interstellar flavour and fits a volume round (no Python, no ledger). Effort: part of the volume batches.

### Side by side

| | 0 | A1 | A2 | B | C | D |
|---|---|---|---|---|---|---|
| batches / agents (estimate) | 0 | 3 / 4-6 | 6-8 / 8-12 | 6-10 / 10-15 + engine | 5-8 / 8-10 (mostly repair) | inside volume |
| new plots / memory | 0 | ~0 | small | high (plots + far cities) | small XML | 0 |
| turn time | 0 | 5-20 ms | 5-20 ms | plots + units + Python transit | small | 0 |
| running game | - | yes | yes | no (B' token only) | yes, but tree changes | yes |
| new game | - | yes | yes | yes | yes | yes |
| AI takes part | - | only with AI-launch Python / projects | same | no (engine round) | AI researches the techs | yes (ordinary buildings) |
| no-FTL kept | yes | yes | yes | yes if written fresh | NO (most content) | yes |
| fits DECISIONS_R14 2 | yes | needs a Python batch (a small "system") | needs a Python batch | NO (map + engine) | NO | yes |
| removal | - | delete batches; save-breaking like every round | same | new games only | very hard | delete batches |

## 4. Real-science anchors (`anchors_interstellar.tsv`, 100 rows)

Sources: 82 Wikipedia articles fetched 2026-12-05 by `W\fetch.py` (plain text in `W\web\`, revision time in each
file) + a few standard references marked as such. Groups: propulsion 21, ships 7, missions / probes 18, objects 7,
messages 5, concepts 6, targets 28, history of discovery 10. Status facts the content must respect (each from the
fetched article):
- Proxima b CONFIRMED (2016); Proxima d CONFIRMED 2025; Proxima c DISPUTED.
- Alpha Centauri A / B: NO confirmed planet; Alpha Centauri Bb DISPROVEN 2015; a JWST point source near A (Aug 2024)
  is a candidate only.
- Barnard's Star: four sub-Earths CONFIRMED (b 2024, all four March 2025); the 2018 "Barnard b" was refuted.
- Tau Ceti: no unambiguous planet as of 2025. Wolf 359: no confirmed planet. Kapteyn b / c REFUTED 2021.
  Gliese 581 d / g refuted (the article lists three planets). Kepler-186f possibly still a candidate.
- Epsilon Indi Ab confirmed and imaged by JWST (2024 release); Epsilon Eridani b "most astronomers regard it confirmed".
- Breakthrough Starshot "on hold indefinitely" (Sep 2025). Bussard ramjet fails (bremsstrahlung losses ~10^9 x).
- Rule-7 cautions: Breakthrough Starshot / Listen and Cosmic Call are privately funded brands (a live core wonder
  already carries the Starshot name); 2I/Borisov and Project Hyperion carry names of living persons - use the
  designation / project, not the person.

## 5. Questions only the player can answer

1. **Whether**: no more interstellar (0 or D) / finish what exists (A1) / a full programme (A2) / stars on the map (B).
2. **Where the story ends**: the ships leave and are remembered (today) / they arrive and the daughter worlds talk
   back, light-speed delays and all (A) / they become places you can see and govern (B, new games only, human only).
3. **The AI**: interstellar stays a player-only story (as the Voyage is today) / rivals launch too (needs AI-side
   Python or launch projects; small extra cost in A).
4. **The old disabled content**: leave it dead (recommended by the facts above) / mine its ideas for new texts
   only / reopen it (breaks the no-FTL rule and the July redesign).
