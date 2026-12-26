# Horizons, round 6 "Atlas" - guide for content authors

You are adding content to **Caveman2Cosmos (C2C)**, a very large Civilization IV: Beyond the Sword mod, as part of an
add-on module called **Horizons**. Rounds 1-5 (372 buildings and wonders, 17 trade goods, 225 event triggers, 38
units, projects, leaders, quests, guide pages, about 1,000 painted pictures) are installed and load cleanly in the
real game. The player's brief for round 6, in full: **"Let's add a lot of new content to make the mod feel even more
sweeping and expansive!"**

Read first, in this order: this file; `content\r6\ENGINE_FACTS_R6.md` (what the engine really does with everything
this round uses - every rule below that is marked [F] comes from it, with DLL line numbers);
`content\r6\SURVEY_R6.md` (what already exists; names that are taken); `content\ROUND2_GUIDE.md` (paths, ground rules,
art request format - still binding); `content\AUTHOR_GUIDE.md` (file skeletons, naming, text rules);
`content\ROUND4_GUIDE.md` (event tools table and event rules) and `content\ROUND5_GUIDE.md` (how the engine runs
events and quests) if your batch has events. `HZ` = `<mod root>\HorizonsDev`, `MOD` = the mod root (read-only for you
unless your task says otherwise). Scratch space: the folder your task names.

## The idea

Rounds 1-5 added things to build and things that happen. Round 6 widens the **world itself**: new places on the map,
new peoples, a choice that marks each age, and a slow road out of the Solar System. Working title "Atlas".

| code | batch | what |
|---|---|---|
| AN | Wonders of nature, Earth | 28 natural wonders = map features with new 3D models |
| AS | Wonders of the Solar System | 18 natural wonders on the Moon, the planets, their moons and beyond Neptune |
| AB | Landmark buildings | a "Wonder of Nature" building for each new wonder + a line any city near a natural wonder can build |
| AV, AW | Voices of the wild | one true story (event) per new wonder, for the civilization that holds it (AV Earth, AW space) |
| AY | The Great Survey | a one-time decision event that puts the new wonders into a game or scenario map that has none; the Python it needs; the patch of the mod's natural-wonder script |
| AP, AQ | Peoples | 16 new civilizations and 17 leaders |
| AA | Spirit of the Age | on entering each era every civilization picks one of three spirits |
| AO, AX | Outbound | great telescopes, probes and the news that comes back (AO); worldships that leave for good (AX) - no faster-than-light travel |
| AG | Guide | generated guide pages, hints, great-people names |

## Tone

True, concrete, plain. A natural wonder's text says what a traveller would see and what science knows about how it
formed, with real numbers (height, age, size) only where you are sure of them. Name the peoples to whom the place
belongs or is sacred, and their name for it, where the history does (Uluru, not only Ayers Rock; Tse'Bii'Ndzisgaii
for Monument Valley; Paektu / Changbai). No "discovered by" for places people already lived beside - say "first
described in writing by", "first reached by a European expedition in". Legends are told as legends. No invented
quotations, no living private persons, no brands as item names, nothing from novels, films or games.
ASCII only in all text (no accents: write "Iguazu", "Galapagos", "Lencois"); no `%` (write "percent"); no `<`, `>`, `&`.

## Naming (binding - art, tools and tests derive file names from these)

| thing | Type | text keys | art |
|---|---|---|---|
| natural wonder | `FEATURE_PLATY_HZ_NW_<NAME>` [F: the Type must contain `_PLATY_`; `HZ_NW_` keeps its picture name clear of round 1] | `TXT_KEY_FEATURE_HZ_NW_<NAME>`, `..._PEDIA` | art define `ART_DEF_FEATURE_HZ_NW_<NAME>`, discovery picture `ART_DEF_MOVIE_HZ_NW_<NAME>` - both are GENERATED later, do not write art-define XML |
| building | `BUILDING_HZ_<NAME>` | `TXT_KEY_BUILDING_HZ_<NAME>`, `_PEDIA`, `_STRATEGY` | `ART_DEF_BUILDING_HZ_<NAME>`; wonders also `ART_DEF_MOVIE_HZ_<NAME>` |
| event trigger / event | `EVENTTRIGGER_HZ_<NAME>` / `EVENT_HZ_<NAME>_<n>` | as in rounds 4-5 | `EventArt` path as in rounds 4-5 |
| unit | `UNIT_HZ_<NAME>` | as in rounds 2-4 | as in rounds 2-4 |
| civilization / leader | `CIVILIZATION_HZ_<NAME>` / `LEADER_HZ_<NAME>` | as batch LD of round 2 | as batch LD |

`<NAME>` is upper-case ASCII with underscores and must be unique across the whole pack: check
`content\r6\names_existing_r6.tsv` (every display name and Type in the game today).

Files per batch (same layout as every earlier round; `<B>` = batch code):

```
HZ\staging\<B>\Modules\Horizons\Horizons_<B>_CIV4<Kind>Infos.xml          (FeatureInfos, BuildingInfos, EventTriggerInfos, EventInfos, UnitInfos ...)
HZ\staging\<B>\XML\GameText\Modules\Horizons\Horizons_<B>_CIV4GameText.xml
HZ\staging\<B>\_work\gen_<b>.py        the generator: ONE table holds every name, number and text; the XML is written from it
HZ\staging\<B>\_work\verify_<b>.py     your checker (rules of your batch that the general validator cannot know)
HZ\staging\<B>\notes_<B>.md            decisions, doubts, deviations, sources for the facts
HZ\staging\<B>\art_<B>.tsv             one row per picture / model the batch needs (see "Art requests")
```

Validate with `python HZ\tools\hz_validate.py HZ\staging\<B>` (0 errors; read every warning) and your own checker.

## Natural wonders (AN, AS) - the rules [F = ENGINE_FACTS_R6.md section A]

1. A natural wonder is a FeatureInfo. The mod's own script puts ONE copy of every feature whose Type contains
   `_PLATY_` on each newly generated map: on a random plot that `canHaveFeature` accepts, has no resource, and has no
   other natural wonder within 2 plots. The `TerrainBooleans` list is the only terrain gate - it also decides land or
   water (list coast / sea / ocean terrains for a water wonder). A PEAK plot is never accepted: a mountain wonder is a
   feature with `bCountsAsPeak` on flat land or hills. [F A3, A4]
2. Tags to use (copy the minimal example in F A2): `Type`, `Description`, `Civilopedia`, `ArtDefineTag`,
   `YieldChanges` (food, production, commerce - three `iYield`), `iMovement` 1 or 2, `iSeeThrough` 1,
   `bNoCity` 1, `bNoImprovement` 1, `bNoBonus` 1, `bNukeImmune` 1, `bIgnoreTerrainCulture` 1, `TerrainBooleans`,
   `WorldSoundscapeAudioScript` (the live value), and only where they fit: `bRequiresFlatlands`, `bNoCoast`,
   `bCoastalOnly`, `bNoRiver`, `bAddsFreshWater`, `iDefense`, `iHealthPercent` (100 = +1 health in every city whose
   37-plot square holds the plot), `bCountsAsPeak`, `iTurnDamage` (hazard, sparingly), `PropertyManipulators` (copy a
   live block exactly, e.g. the Great Barrier's). ALWAYS `<iAppearance>-1</iAppearance>` (corrected after bench run
   r6b: with the default 0 the game's start "sweetening" plants any feature that gives food or production around
   every capital - the Maelstrom appeared 17 times) and at least 1 food or 1 production (a feature with neither is
   deleted near capitals). Never `iDisappearance`, `iGrowth`, `iSpread`, `bImpassable`, `bAddsFreshWater` (it only
   misleads in this DLL). Never list TERRAIN_SUN or TERRAIN_ORBIT (a feature would switch their impassability off). [F A6]
3. Yields: the 22 old wonders give none (the Great Barrier 1 / 0 / 2). New ones give a modest plot yield that fits
   what the place is - total 2 to 5, mostly commerce; a food source (falls, a bird-rich island) may give food, a
   quarry-like or geothermal place production. A `bCountsAsPeak` wonder yields nothing and cannot be entered until the
   owner can pass peaks (Mountaineering): give those three or four a slightly higher yield and say so in the notes.
   Space wonders sit on terrain that yields 0 / 0 / 2: give 3 to 6 in total, mostly commerce (research is commerce).
4. The discovery popup shows the picture for 3 seconds and then the `Civilopedia` text: write that text to be read
   in a popup - 70 to 120 words, the single most striking fact first.
5. One wonder, one body: every space wonder lists only terrains of its own body. Bodies are small (a moon is 9 to 37
   plots on a Standard map) and wonders keep 2 plots apart, so at most one wonder per small moon and two per planet.

## Landmark buildings (AB) [F section B]

`PrereqOrFeature` (nesting in F B8) = "one of these features lies in the city's current work radius on a plot that the
city's team owns or nobody owns". Checked at construction only: the building keeps working afterwards. The game
prints the requirement, and the feature's Civilopedia page lists the buildings it enables.

## Events (AV, AA, AO, AY) [F section C]

Everything in rounds 4-5 still holds. New for this round:
* A plot-picking trigger for "the civilization that holds wonder X": `iNumPlotsRequired 1`, `bOwnPlot 1`,
  `FeaturesRequired` with that one feature, NO `bPickCity` (the engine then takes the player's nearest city to the
  plot as the event's city - city effects and building grants land there). The text has no placeholder for a
  feature's name, so write one trigger per wonder and name the wonder in the text. [F C9]
* Never use `iFeatureChange -1` (it removes ANY feature, a wonder too). [F C10]
* The capital: `bPickCity 1` + `BuildingsRequired` BUILDING_PALACE + `iNumBuildings 1`. [F C12]
* "On entering era N", exactly once and never as a backlog in an old save: `iWeight -1`, not recurring,
  `OrPreReqs` = the era's gateway tech, `ObsoleteTechs` = the next era's gateway tech (table in
  `content\r6\DESIGN_R6.md` section 7: every tech of an era needs that era's `*_LIFESTYLE` tech - proven by closure
  over the whole tree). [F C13]
* Python hooks exist (`PythonCanDo`, `PythonCallback`, `PythonHelp` ...) but only batch AY uses them.

## Art requests (`art_<B>.tsv`)

Tab-separated, header `id kind subject brief`:
* `id` = the art id the tools derive from the Type (lower-case Type without its class prefix, e.g. `hz_nw_grand_canyon`,
  `hz_spirit_bronze`);
* `kind` = `icon` (64x64 button), `splash` (720x480 wonder or discovery picture), `event` (256x256), `model` (3D
  landmark), `portrait`, `flag`;
* `subject` = what it is in five words; `brief` = two or three sentences a painter or modeller who has never seen the
  place can work from: the shapes, the colours, the one thing that makes it recognisable, and for a `model` the
  footprint and relative height (the model stands on ONE map plot and is seen from above at an angle, about the size
  of the game's mountain).

## The batches

The natural wonders are FIXED (names and Types below); AN / AS write them, AB / AV / AY refer to them by these Types
without waiting for each other. Art id of a wonder = `hz_nw_<name>` in lower case.

### AN - Wonders of nature, Earth (28)

`FEATURE_PLATY_HZ_NW_<NAME>`; the terrain column is the starting point - adjust only with a reason (every wonder must
be placeable on ordinary maps: two to four common terrains). Land wonders: `bRequiresFlatlands 1`.

| NAME | display name | region | terrains | what it is / model idea |
|---|---|---|---|---|
| GRAND_CANYON | Grand Canyon | N America | ROCKY BADLAND DESERT SCRUB | canyon cut into a striped plateau |
| MONUMENT_VALLEY | Monument Valley | N America | DESERT SCRUB BADLAND | buttes and mittens on a red plain |
| BEAR_LODGE | Bear Lodge (Devils Tower) | N America | PLAINS GRASSLAND | columnar monolith; Lakota Mato Tipila |
| GIANT_SEQUOIAS | Giant Sequoias | N America | GRASSLAND TAIGA LUSH | grove of enormous trunks |
| GREAT_GEYSIR | Great Geysir | Iceland | TUNDRA TAIGA PERMAFROST ROCKY | the spring that named all geysers; steam, silica terrace |
| TORRES_DEL_PAINE | Torres del Paine | S America | TUNDRA TAIGA PLAINS | three granite towers (counts as peak) |
| SALAR_DE_UYUNI | Salar de Uyuni | S America | SALT_FLATS DESERT | white polygon flat, cactus island |
| IGUAZU_FALLS | Iguazu Falls | S America | LUSH GRASSLAND MUDDY | wide horseshoe falls (adds fresh water) |
| PERITO_MORENO | Perito Moreno Glacier | S America | TUNDRA PERMAFROST ICE TAIGA | blue ice wall |
| GALAPAGOS | Galapagos Islands | S America | COAST_TROPICAL SEA_TROPICAL (water) | volcanic islets |
| MATTERHORN | Matterhorn | Europe | TUNDRA TAIGA PERMAFROST JAGGED ROCKY | pyramidal horn (counts as peak) |
| MAELSTROM | Maelstrom (Moskstraumen) | Europe | COAST_POLAR SEA_POLAR COAST SEA (water) | tidal whirlpool |
| CAPPADOCIA | Fairy Chimneys of Cappadocia | Anatolia | ROCKY PLAINS BARREN | cones with dark caps |
| TSINGY | Tsingy de Bemaraha | Africa | SCRUB PLAINS LUSH | grey limestone blades |
| RICHAT | Richat Structure | Africa | DESERT DUNES | concentric rings, low relief ("Eye of the Sahara") |
| DALLOL | Dallol | Africa | SALT_FLATS DESERT | yellow-green acid terraces |
| SOSSUSVLEI | Sossusvlei | Africa | DUNES DESERT | red star dunes, white pan, dead trees |
| BAOBABS | Avenue of the Baobabs | Africa | SCRUB PLAINS | fat-trunked trees |
| ZHANGJIAJIE | Zhangjiajie Pillars | Asia | LUSH GRASSLAND MUDDY | sandstone pillar forest |
| ZHANGYE_DANXIA | Zhangye Danxia | Asia | ROCKY BADLAND BARREN | rainbow-striped ridges |
| KAILASH | Mount Kailash | Asia | JAGGED PERMAFROST TUNDRA ROCKY | striated snow pyramid (counts as peak) |
| HA_LONG_BAY | Ha Long Bay | Asia | COAST_TROPICAL COAST (water) | karst islets |
| CHOCOLATE_HILLS | Chocolate Hills | Asia | GRASSLAND LUSH | many round hills |
| HEAVEN_LAKE | Heaven Lake (Mount Paektu) | Asia | TAIGA ROCKY TUNDRA | caldera lake (adds fresh water) |
| BUNGLE_BUNGLE | Bungle Bungle Range | Oceania | SCRUB PLAINS BARREN | striped beehive domes (Purnululu) |
| TWELVE_APOSTLES | Twelve Apostles | Oceania | COAST SEA (water) | limestone sea stacks |
| EREBUS | Mount Erebus | Antarctica | ICE PERMAFROST | ice volcano, lava lake, steam |
| GREAT_BLUE_HOLE | Great Blue Hole | Caribbean | COAST_TROPICAL SEA_TROPICAL (water) | dark blue circle in a reef |

Water wonders: list coast terrains first (a city must be able to reach the plot); ships may enter (`iMovement 2`).

### AS - Wonders of the Solar System (18)

Same mechanism. Terrain = the body's own terrain(s) only (table in F A5). All 18 are placed on every Sol map.

| NAME | display name | body | terrains | what it is / model idea |
|---|---|---|---|---|
| TYCHO | Tycho Crater | Moon | LUNAR_HIGHLAND | rayed crater with central peak |
| SHACKLETON | Shackleton Crater | Moon | LUNAR_HIGHLAND LUNAR_REGOLITH | permanently shadowed bowl, sunlit rim |
| CALORIS | Caloris Basin | Mercury | MERCURY | multi-ring impact basin |
| MAXWELL_MONTES | Maxwell Montes | Venus | VENUS_HIGHLANDS | radar-bright massif, highest on Venus |
| OLYMPUS_MONS | Olympus Mons | Mars | MARTIAN_ROCKY MARTIAN_PLAINS MARTIAN_BARREN | shield volcano with caldera and scarp |
| VALLES_MARINERIS | Valles Marineris | Mars | MARTIAN_ROCKY MARTIAN_BARREN MARTIAN_DESERT | canyon system |
| GREAT_RED_SPOT | Great Red Spot | Jupiter | JUPITER | red storm oval (flat) |
| LOKI_PATERA | Loki Patera | Io | IO | black lava lake with glowing rim |
| CONAMARA_CHAOS | Conamara Chaos | Europa | EUROPA | broken ice rafts, red-brown cracks |
| VALHALLA | Valhalla Basin | Callisto | CALLISTO | bright centre, concentric rings |
| SATURN_HEXAGON | Saturn's Hexagon | Saturn | SATURN | hexagonal cloud pattern (flat) |
| SHANGRI_LA | Shangri-La Dune Sea | Titan | TITAN | dark linear dunes under orange haze |
| TIGER_STRIPES | Tiger Stripes of Enceladus | Enceladus | ENCELADUS | blue fractures with ice plumes |
| WUNDA | Wunda Crater | Umbriel | UMBRIEL | dark crater with a bright ring floor |
| GREAT_DARK_SPOT | Great Dark Spot | Neptune | NEPTUNE | dark oval with white companion clouds |
| TRITON_GEYSERS | Geysers of Triton | Triton | TRITON | dark plumes on pink nitrogen ice |
| HALLEY | Halley's Comet | beyond Neptune | OUTER_SOLAR_SYSTEM TRANSNEPTUNIAN_SPACE | dark nucleus, faint coma (it spends most of each orbit out there) |
| ARROKOTH | Arrokoth | Kuiper belt | TRANSNEPTUNIAN_SPACE KUIPER_BELT_OBJECT | red contact binary |

Science honesty: say what is observed and what is inferred (the Great Dark Spot of 1989 was gone by 1994 and others
have come and gone since; Titan's possible cryovolcanoes are possible, not proven).

### AB - Landmark buildings (53)

1. 46 x `BUILDING_HZ_WONDER_OF_NATURE_<NAME>`, display "Wonder of Nature (<short name>)" - the mod already has one
   such building for each of its 21 old wonders (`BUILDING_WONDER_OF_NATURE_ULURU` ... in
   `MOD\Assets\XML\Buildings\Regular_CIV4BuildingInfos.xml`: TECH_LANGUAGE, iCost 10, `PrereqOrFeature` that wonder,
   a few yields, culture, happiness, a trade route, great-people points, `TechCommerceChanges`). Read at least eight of
   them, tabulate their numbers, and write the 28 Earth ones INSIDE that envelope, each with a mix that fits the place
   (do not copy the `EnabledCivilizationTypes` block). The 18 space ones: map categories of the body (see how
   Pepper2000 / FutureBuildings buildings of that body declare them), a late tech that fits (the body's first colony
   tech or later), FutureBuildings cost style (`iHurryCostModifier 10000`), effects leaning to research and culture,
   sized like an ordinary building of that era, never like a wonder.
   Their icon is the wonder's own button: art row `hz_wonder_of_nature_<name>  icon  = hz_nw_<name>`.
2. A generic line for ANY natural wonder on Earth (all 22 old `FEATURE_PLATY_*` + the 28 new in `PrereqOrFeature`):
   Pilgrims' Rest (Classical or Medieval), Landscape Painters' Colony (Renaissance), Scenic Railway (Industrial),
   Visitor Centre (Atomic, Tourism), Field Research Station (Information). For any of the 18 space wonders: Rover
   Trail (Nanotech), Planetary Park (Transhuman). Check each name against `names_existing_r6.tsv` (taken already:
   National Park, Ranger Station, UNESCO Heritage Site, Hostel) and rename if it collides. Ordinary buildings, own icons.

### AV - Voices of the wild (one story per new wonder, 46)

`EVENTTRIGGER_HZ_AV_<NAME>` with three choices `EVENT_HZ_AV_<NAME>_1..3`, for the civilization that owns the wonder's
plot (pattern above). The story is the true human history of the place told as happening now to the player's people:
the first ascent of the Matterhorn and the rope that broke (1865); the tortoises and finches of the Galapagos; Poe and
Verne making the Maelstrom famous; the kora, the pilgrim circuit round Kailash; the Lakota and Kiowa story of the bear
and the seven sisters at Bear Lodge; Ross naming Erebus after his ship; for space wonders the real story of how it was
found (Linda Morabito and Io's plume, 1979; Cassini at Enceladus, 2005) leading into what colonists do there.
Rules: fires once per civilization (not recurring); a technology prerequisite that puts it in the right age (and
`ObsoleteTechs` where the story would be absurd later); `iWeight` and `iPercentGamesActive` as round 4 used for
once-per-game stories; one choice costs nothing at all; no choice harms the wonder; effects modest and local (the
nearest city), a permanent `PlotExtraYields` of +1 on the wonder's own plot is allowed as a reward (the trigger is
non-recurring). `EventArt`: the wonder's discovery picture cropped square - art row `hz_av_<name>  event  = hz_nw_<name>`.
Two authors: AV = the 28 Earth stories, AW = the 18 space stories (separate batch folders `AV` and `AW`).

### AY - The Great Survey (Python)

See the task text given to the AY author. In short: `Assets\Python\Contrib\HzAtlas.py`; thin wrappers appended to
`Assets\Python\EntryPoints\CvRandomEventInterface.py`; a quota patch in `Assets\Python\Platyping\NaturalWonders.py`
(of the 28 Earth wonders place a random Duel 8 / Tiny 12 / Small 16 / Standard 20 / Large 24 / Huge and larger: all);
a one-line guard in `canDoNewVolcano` (no new volcano on any `_PLATY_` feature); one global, non-recurring trigger
`EVENTTRIGGER_HZ_GREAT_SURVEY` with two choices.

### AP / AQ - Peoples (16 civilizations, 17 leaders)

Recipe: SURVEY_R6.md section b, "How batch LD did it" (generator `HZ\staging\LD\_work\gen_ld.py`, texts, validator
rules). New this round: every civilization is NEW (no merge entries needed).
* AP: Vietnam (Trung Trac; Le Loi), Majapahit (Gajah Mada), Chola (Rajaraja I), Nubia (Amanirenas), Swahili Coast
  (al-Hasan ibn Sulaiman of Kilwa), Kongo (Mvemba a Nzinga - known as Afonso I of Kongo; do NOT use the bare display
  name "Afonso I", Portugal has it), Phoenicia (Hiram I), Armenia (Tigranes the Great).
* AQ: Georgia (Tamar), Hungary (Matthias Corvinus), Venice (Enrico Dandolo), the Huns (Attila), Mapuche (Lautaro),
  Shawnee (Tecumseh), Haiti (Toussaint Louverture), Gran Colombia (Simon Bolivar).
City lists: at least 30 real places of that people in a sensible order (capital first), spelled in ASCII. Traits,
personality and flavours express what the leader is known for. Each batch also writes `core_patch_<B>.tsv`
(`civ Type, latitude, longitude` for Culturally Linked Starts; `female leader Type` rows) - the tools apply it.
Art rows: one `portrait` per leader (the pack paints each leader in the art of their own culture: say which
tradition - e.g. Dong Son bronze drum figures, Majapahit terracotta and wayang, Chola bronze, Meroitic relief, ...
and what the leader holds or wears), one `flag` per civilization (a simple white emblem that reads at 32 pixels).

### AA - Spirit of the Age (10 eras x 3)

`EVENTTRIGGER_HZ_AGE_<ERA>` (capital pattern + era pattern above), choices `EVENT_HZ_AGE_<ERA>_1..3`, each granting
`BUILDING_HZ_SPIRIT_<NAME>` ("Spirit of Bronze", "Spirit of the Plough" ... - draft names in DESIGN_R6.md section 7;
improve them, keep "Spirit of ..."). The building: event-only (`iCost -1`, no PrereqTech - the round-4 memorial and
round-5 crown pattern), never captured, one modest EMPIRE-WIDE effect that expresses the spirit, about as strong as
one civic option of that era; `ObsoleteTech` = the gateway tech two eras later (a spirit lasts its own era and the
next; Transhuman and Stellar spirits never obsolete). The three spirits of an era must be different KINDS of choice
(e.g. growth / knowledge / arms), all free, none a trap. Trigger text: 60-90 words that make the player feel the
age turning, in the voice of a chronicle; each choice: one line. Art: one `event` picture per era, one `icon` per spirit.

### AO / AX - Outbound

The mod has no faster-than-light travel: its endgame is the Solar System. The cosmos beyond is reached by looking, by
probes that take decades, and by people who leave and never come back. Existing content to build ON, not duplicate
(SURVEY_R6.md section e): Breakthrough Starshot, Interstellar Probe, Bracewell Probes, Voyager Program, New Horizons,
Kepler and James Webb telescopes, SETI Program, Encyclopedia Galactica, The Heliopause Beacon, Exodus, Kuiper Belt
Enzmann Starship, the round-3 seed ships and liners, the round-5 Golden Record. Hard science only: no aliens met, no
signals decoded; real stars and real (named, confirmed or candidate - say which) exoplanets.
* AO: six new wonders (working list: Solar Gravitational Lens Telescope; Starshade Flotilla; Daedalus Starprobe;
  Oort Relay Chain; the Frozen Ark; Sailbeam Array) and about 14 events - the reports that come back, each tied by
  `BuildingsRequired` to the existing or new wonder that makes it possible (flyby pictures of Proxima b decades after
  Starshot; Voyager crossing the heliopause; the lens telescope resolving continents on another Earth; an honest
  "possible biosignature, still argued over").
* AX: the Worldship Yard (national wonder, orbital megacity) and six named worldships - world-limited units
  (`iMaxGlobalInstances 1`: each can be built once, ever) bound for six real nearby stars, with a one-way action
  "Depart" inside a big city: citizens leave for good, the city gets an event-only memorial building, everybody gets
  the news. Then about 8 "letters" events tied to the memorials. Outcome missions with embedded Python: read
  `HZ\staging\OU\notes_OU.md` and `HZ\staging\QP\notes_QP.md` first and test the blocks with `HZ\staging\QP\py_check\`.

### AG - Guide (after the others): pages "Atlas 1-n", hints, great-people names, generator `tools\gen_ag.py`.

## Hand back

Reply with: the files, the validator's and your checker's final lines, a table of what you made (name, where / when,
one-line effect), and an honest list of what you are unsure of. Keep it compact.
