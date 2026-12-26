# Batch LA - "the Fathom" (round 11 "Grandeur"): living and working under the sea

Author `r11-la`, 2026-11-28. Generator `_work\gen_la.py` (ONE table), checker `_work\verify_la.py`, fact check
`_work\factcheck_LA.md`, web answers `_work\web_answers_LA.md`, read-only probes `_work\peek_la.py`, `_work\probe_la.py`.

REVIEW 2026-11-28 (r11-rev-t6, on the FINAL plan): `_workeview_LA.md` supersedes this file where they differ.
In short: all 7 technologies placed (no PROVISIONAL); the World Wonder BUILDING_HZ_WINCHESTER_CATHEDRAL is displayed
as "Winchester Diving Works" (the diver's feat is the subject); the Helmet Diver is DROPPED (all its builds are in
UR's Bucket Dredger); the Offshore Platform re-home is WITHDRAWN (Offshore Engineering at new 115 > the author's 108);
the capstone trimmed to the rule (14.8 against 14.7) with `bForceNoPrereqScaling`; Sealab II, Oil Rocks and Aquarius
raised over the Atomic median at their final prices; the Saturation Diving and Underwater Habitats quotations replaced
(verified Bond sentence; the film title "World Without Sun"); the form feeds that broke techs_LA.tsv lines 7-8 fixed.

## 1. The list (written first)

Technologies (`must` rows of TECH_DRAFT_R11.tsv, batch LA; T = 7). Underwater Habitats is the science scout's row
moved here by decision 4 (scout page `scout\quest.md`); Offshore Engineering and the Diving Bell by the same decision.

| tech | era (plan / draft) | content |
|---|---|---|
| TECH_HZ_DIVING_BELL Diving Bell | Medieval (plan x59, cost_col 49) | Salvage Wharf |
| TECH_HZ_HELMET_DIVING Helmet Diving | Industrial (draft) | Recompression Chamber; WW Winchester Cathedral (the diver William Walker's underpinning, 1906-11); unit Helmet Diver |
| TECH_HZ_SUBMARINE_CABLES Submarine Cables | Industrial (draft) | Cable Station; capstone NW Porthcurno Cable Station (BUILDING_HZ_CAPSTONE_FATHOM) |
| TECH_HZ_SATURATION_DIVING Saturation Diving | Atomic (draft) | Saturation Complex; WW Sealab II |
| TECH_HZ_OFFSHORE_ENGINEERING Offshore Engineering | Atomic (draft) | Offshore Supply Base; WW Oil Rocks (Neft Dashlari, Caspian, 1949) |
| TECH_HZ_UNDERWATER_HABITATS Underwater Habitats | Atomic (draft) | Aquanaut Station; WW Aquarius Reef Base |
| TECH_HZ_EXTRATERRESTRIAL_SUBMERSIBLES Extraterrestrial Submersibles | Transhuman (draft) | space: Kraken Mare Survey Station (Titan: TITANIC + the methane sea), Europan Hydrobot Bay (ice moons: JOVIAN + Europa / Enceladus / subsurface-ocean terrain); unit Titan Submarine |

Counts: 8 ordinary buildings (6 Earth + 2 space), 4 World Wonders, 1 capstone National Wonder, 2 units, 1 re-home
proposal, 10 great-people names, 2 hints. By era: Medieval 1 building; Industrial 4 buildings + 1 unit; Atomic 6
buildings; Transhuman 2 buildings + 1 unit.

One-line effects (the generator's summary column in `_work\items_LA.tsv` is authoritative):
- Salvage Wharf: coastal; +2 gold, +1 production, ships heal faster.
- Recompression Chamber: coastal; +2 health, +1 research, a Doctor slot.
- Winchester Cathedral: culture (doubles), happiness, production, Great Engineer points; needs pop 8 and a
  Recompression Chamber (so it is coastal through its prerequisite).
- Cable Station: coastal; +1 trade route (precedent: the live Telegraph Station, Industrial, a REG building with
  `iTradeRoutes` 1), +10 percent foreign trade-route yield (precedent: Conference Hall, Industrial, 10), gold, research.
- Porthcurno Cable Station (capstone): coastal; every Cable Station +1 gold and every Recompression Chamber +1
  research; foreign trade, gold, research, education, Great Merchant points; Tradition of the Fathom; needs 2 Cable
  Stations and 2 Recompression Chambers.
- Saturation Complex: coastal; +3 production, +1 health, an Engineer slot.
- Sealab II: coastal; research, culture, production, health, experience for ships, Great Scientist points; needs a
  Saturation Complex.
- Offshore Supply Base: coastal; production, gold, +10 percent sea-unit production, water pollution.
- Oil Rocks: coastal; much production and gold, sea-unit production, Great Engineer points; needs an Offshore Supply
  Base.
- Aquanaut Station: coastal; research, health, education.
- Aquarius Reef Base: coastal; much research, education, Great Scientist points; needs an Aquanaut Station.
- Kraken Mare Survey Station (Titan cities beside the methane sea): research, production, some gold and culture.
- Europan Hydrobot Bay (ice-moon cities): research, gold, +1 happy, a Scientist slot.

Units: Helmet Diver (Industrial underwater work party: a sea worker for underwater works, clone of
UNIT_WORKBOAT_MODERN, keeps the clone's upgrade to the Constructor Ship), Titan Submarine (Transhuman explorer on
Titan, clone of UNIT_HZ_ORBITAL_SURVEYOR, keeps the clone's upgrade to the Recon Probe). Neither is in
`units\UNITS_PLAN_R11.tsv`; UR's Urinatores, Bucket Dredger and Platform Supply Vessel (which "prefers" Offshore
Engineering) are not duplicated.

Names: every display name passed `python tools\names_r11.py --mine LA` (all free); `--batch LA`: 0 clashes. Avoided:
"Diving School" (0.96 like the live Driving School), "Vasa Salvage" (a salvage is an event, not a building; the Vasa
is on the Diving Bell pedia), "Heart's Content Cable Station" (two cable stations on one technology would repeat;
the capstone took Porthcurno), "Conshelf Two" (Sealab II and Aquarius chosen; Conshelf is in the texts), "Troll A
Platform" (owned by a living company; on the Offshore Engineering pedia only), "Kraken Mare Expedition" as a space
wonder (PH left the Titan submarine to this thread as a unit; one space WW would have cost the fourth Earth wonder).
Great-people names Edmond Halley (AG) and John Smeaton (TY) are already used, Jacques Cousteau (AG) too.

## Plan status

2026-11-28 (hand-back): `TECH_PLAN_R11.tsv` holds a round-11 row for 1 of the 7 LA technologies (Diving Bell x59,
MEDIEVAL, cost_col 49; the draft said Renaissance); `weave\plan_by_thread_r11.tsv` and `TECH_PLAN_R11.final` do not
exist yet. Helmet Diving, Submarine Cables (Industrial 66), Saturation Diving, Offshore Engineering, Underwater
Habitats (Atomic 78) and Extraterrestrial Submersibles (Transhuman 115) are PROVISIONAL (gen_la.py prints
`PROVISIONAL:` and uses the middle cost_col of the draft era). The spares (Hydrothermal Vents, Liquid Breathing) are
not placed. Re-run `python _work\gen_la.py` and `python _work\verify_la.py` when the plan is complete: prices,
values and the unit windows follow. Underwater Habitats may land in the Information era (its draft window is new
columns 111-130): then its wonder is judged against 3.49 (it has 6.35 per 1,000 at the provisional price, so about
1.8 x headroom for a dearer column). A dropped technology: move its buildings to the thread neighbour (`tech=`) and
delete its `TECHS[...]` entry (gen_la stops with "techs not matching" otherwise). Technology strategy texts name only
what the technology brings (no "leads to", THREAD_NOTES 3).

## 2. Decisions and numbers

- **Coast gate**: every Earth building has `bWater 1` (the construction-only coast rule of every live harbour
  building) except Winchester Cathedral, which needs a Recompression Chamber in its city (coastal); verify_la.py
  checks both forms.
- **No obsolescence** on any LA building: nothing needs an XR fold, and the capstone's prerequisites never obsolete.
- **Gates**: each World Wonder needs pop and the batch's ordinary building of its technology in the city.
- **Tags**, all live-used: CommerceChanges, YieldChanges, iHappiness, iHealth, iTradeRoutes (Telegraph Station),
  iForeignTradeRouteModifier (Conference Hall, Harbor), HealUnitCombatTypes UNITCOMBAT_HEALS_AS_NAVAL (Drydock,
  Commercial Port), DomainProductionModifiers / DomainFreeExperiences (Port, Drydock), SpecialistCounts
  (DOCTOR, ENGINEER, SCIENTIST), CommerceChangeDoubleTimes, GlobalBuildingExtraCommerces, PrereqAmountBuildings,
  PrereqOrTerrain (FB5 Kraken Mare Port, FB5 Europan Ocean Drill Station: same terrains), PropertyManipulators
  (TOURISM, EDUCATION, WATER_POLLUTION), GreatPeopleUnitType (UNIT_GREAT_ENGINEER, UNIT_SCIENTIST, UNIT_MERCHANT).
- **Empire-wide effects** (THREAD_NOTES 9): only the capstone's GlobalBuildingExtraCommerces (every capstone of
  rounds 7, 8, 11). The Cable Station's trade route is local to its city (precedent Telegraph Station, same era).
  Nothing adds population or food.
- **World Wonders** (verify_la.py, `tools\wonder_rebalance.py` value() per 1,000 hammers vs the core era median, at
  the provisional costs): Winchester Cathedral 6.96 (Industrial 5.63), Sealab II 6.42, Oil Rocks 6.73, Aquarius Reef
  Base 6.35 (Atomic 5.24).
- **Capstone** Porthcurno Cable Station (`BUILDING_HZ_CAPSTONE_FATHOM`) on Submarine Cables (3rd of 7): needs 2 Cable
  Stations + 2 Recompression Chambers (neither obsoletes; counts scale with map size as in round 8), +1 gold on every
  Cable Station, +1 research on every Recompression Chamber; value 19.3 against the capstone rule's target 12.5
  (1.5 x own cost x the Industrial median) - designed to the rule from the start (DECISIONS 10, RP ruling), with a
  margin for a dearer final column. `FreePromoTypes PROMOTION_HZ_TRADITION_FATHOM` (staged by NA: amphibious, for
  strike teams and recon units) immediately before `MapCategoryTypes`; `USE_TRADITION` switch in the generator.
- **Technology effects**: none on all 7. Flavours 2-3 per technology, no FLAVOR_MILITARY.

### Space buildings (ROUND9_GUIDE 5 by hand; verify_la.py prints the sums)

Both on Extraterrestrial Submersibles (Transhuman, the thread's last technology); ratings 1/1/1/1,
`iHurryCostModifier` 10000, `iConquestProb` 66, cost = rule_REG at the cost_col.

| building | map categories + gate | cap (Transhuman ordinary) | used |
|---|---|---|---|
| Kraken Mare Survey Station | TITANIC only + `PrereqOrTerrain` TERRAIN_METHANE_OCEAN (the FB5 Kraken Mare Port's gate) | commerce <= 60, production <= 15, happy+health <= 5, slots <= 2, one percent modifier <= 3, no food, no per-citizen, no trade routes | commerce 40 (6 gold, 30 research, 4 culture), production 6, nothing else |
| Europan Hydrobot Bay | JOVIAN only + `PrereqOrTerrain` TERRAIN_EUROPA / TERRAIN_ENCELADUS / TERRAIN_SUBSURFACE_OCEAN (all three carry JOVIAN; FB5 Europan Ocean Drill Station uses Europa + subsurface ocean) | same | commerce 40 (10 gold, 30 research), +1 happy, 1 Scientist slot |

The validator notes the named worlds as allowed (DECISIONS_R11 10) and WARNS `R9-M3 terrain / feature gate outside BZ
/ BR / wonders`: kept on purpose - without the terrain gate a JOVIAN building could be built in any outer-system
city (TERRAIN_URANUS carries JOVIAN too), and the live FB5 buildings of the same worlds gate the same way. No colony
core is added and none is required (memory: never add a Jovian colony core).

## 3. Units (PRIMER 4.4; DECISIONS_R11 7.2-7.5, 10)

| unit | clone | tech | edits (`_work\diff_LA.txt`) | upgrades to | window (new grid) |
|---|---|---|---|---|---|
| Helmet Diver | UNIT_WORKBOAT_MODERN (Screw Propeller x80, 492 hammers, work rate 300, 4 moves) | Helmet Diving (provisional, x83-84) | iCost 560, iMoves 3, iWorkRate 400, Builds replaced by the underwater list (tunnel, reef lighthouses x3, tidal harness, sea mill, artificial reef) | UNIT_CONSTRUCT_SHIP (Machine Learning x128; the clone's own link) | >= 44 columns |
| Titan Submarine | UNIT_HZ_ORBITAL_SURVEYOR (Astrogation Constellation x156, 3000, str 30, 20 moves) | Extraterrestrial Submersibles (provisional, x154-156) | iCost 2700, iMoves 10, iCombat 20, MapCategoryTypes TITANIC only | UNIT_HZ_RECON_PROBE (Planet Scouting x176; the clone's own link) | >= 20 columns |

- **Helmet Diver** is a SIDEGRADE sea worker beside the line (Workboat (Modern) -> UR's Bucket Dredger -> UR's Platform
  Supply Vessel -> Constructor Ship), as the live single-purpose UNIT_OFFSHORE_PLATFORM is: fewer builds, faster at
  them. No unit upgrades INTO it, so it cannot hide anything; it is hidden only once the Constructor Ship is
  trainable in the city (its gates are the target's own: the edge only makes the target LESS often available,
  DECISIONS 7.4). Its builds need their own techs (tunnel Civil Engineering x85, tidal works Ecology, artificial reef
  Marine Biology x79, reef lighthouses Engineering) - all live builds.
- **Titan Submarine** keeps the Surveyor's `PrereqOrBuildings` (one of six space docking buildings; on Titan that is
  BUILDING_TITAN_AIRPORT at Abyss Colonization x157 or the Deep Space Docking Bay), its ObsoleteTech Planet Scouting
  (x176, the same column as its upgrade) and DOMAIN_LAND (every space unit is land-domain; the methane sea terrain
  has no `bWater`). Map category TITANIC alone, as UN's Titan Infantry. Its window opens when the first Titan dock
  stands and closes at x176: about 19-20 columns, over the 8-column rule.
- Role scan: no merge edge is written, no live unit gains a target - nothing to scan. Art: the clones' live defines
  (ART_DEF_UNIT_WORKBOAT_MODERN, the Surveyor's define) with a new Type and Button; buttons requested in art_LA.tsv.
- Not taken: Diving Bell Barge (a sea worker at x59 would sit inside UR's Urinatores / Workboat line), Cable Ship
  (no honest game function without an improvement; see 7), Diving Support Vessel (overlaps UR's Platform Supply
  Vessel at the same columns), Deep Submergence Vehicle (the spare Hydrothermal Vents is not placed; bathyscaphes are
  the Quest's).

## 4. Sources (every historical claim; second sources and corrections in `_work\factcheck_LA.md`)

W = confirmed in `_work\web_answers_LA.md` (Wikipedia pages fetched 2026-11-28, URL per answer); "memory" = standard
reference fact not re-checked this session (listed for the reviewer in factcheck_LA.md).

Technologies:
- TECH_HZ_DIVING_BELL: Aristotle's cauldron (W, "Diving bell", with the quotation); de Lorena 1535 (W; "Lake Nemi"
  memory - the page says a lake near Rome); Vasa sank 10 August 1628 on her maiden voyage, 1663-1665 salvage, more
  than 50 guns, Swedish and Finnish divers, simple diving bell (W, "Vasa (ship)"); Halley 1691, weighted barrels of
  air (W); Smeaton 1789, force pump (W - the draft's "Ramsgate 1788" was corrected); caisson for bridge foundations
  (memory, worded generally).
- TECH_HZ_HELMET_DIVING: Deane smoke helmet patent 1823, diving helmet 1828 (W, "Standard diving dress"); Siebe
  improved it in the 1830s (W); Royal George sank 29 August 1782 at Spithead; Pasley from 1839, explosions, site
  clear by 1843 (W, "HMS Royal George (1756)"); Haldane, Boycott and Damant 1908, first decompression tables, paper
  title (W, "John Scott Haldane"); oxygen prebreathing before spacewalks rests on the same physiology (memory,
  worded generally).
- TECH_HZ_SUBMARINE_CABLES: gutta-percha (W); Dover-Calais 1851 (memory; W gives the first cross-Channel cable of
  1850); 1858 cable worked about three weeks, Victoria-Buchanan messages (W); Great Eastern at Heart's Content 27 July
  1866, 1865 cable grappled and completed September 1866 (W); Thomson's mirror galvanometer (W); depth "more than
  three kilometres" (memory); Pacific 1902 and the All Red Line (W); Paris convention 14 March 1884 (memory - not on
  the pages read); directors' message, first sentence (W).
- TECH_HZ_SATURATION_DIVING: Bond, Genesis from 1957 (W, "George F. Bond"); Stenuit / Link, 6 September 1962, 61 m,
  one day, Mediterranean (W2: research/factfetch/fetch_039_a8ca6e578d.md, from "SEALAB"; Villefranche memory); Conshelf 1962-63, Sealab I 1964 and II 1965 (W); 534 m in 1988 by Comex divers in
  the Mediterranean during pipeline connection (W, "Saturation diving"); Bond quotation fragment (W).
- TECH_HZ_OFFSHORE_ENGINEERING: Truman claim 28 September 1945 (W); Geneva convention 29 April 1958 (W); 1947 first
  well out of sight of land, Gulf of Mexico (W, "Oil platform"); Oil Rocks from 7 November 1949 (W); Ekofisk 1969
  (memory); Piper Alpha 6 July 1988, 167 dead, safety-case regulations 1992 (W); Troll A towed May 1995, 472 m,
  tallest structure ever moved (W).
- TECH_HZ_UNDERWATER_HABITATS: Conshelf off Marseille 1962 and Red Sea 1963 (W, "Precontinent"); Sealab 1964-1969
  (W); Tektite 1969-70, NASA's interest in isolation, the all-female team of 1970 (W); Aquarius built 1986, Virgin
  Islands, Conch Reef 1993, NEEMO since 2001 (W); quotation from The Silent World (memory - VERIFY).
- TECH_HZ_EXTRATERRESTRIAL_SUBMERSIBLES: Kraken Mare discovered by Cassini 22 July 2006, largest sea, a little larger
  than the Caspian, methane-rich (W); Titan Submarine study from 2014 at Glenn, Kraken or Ligeia Mare, about 6 m,
  radioisotope power (W); Europa / Enceladus oceans and Cassini through the Enceladus plumes (memory, standard);
  cryobot-hydrobot concept (W only as an artist's impression - text says "engineers have proposed"); Galileo's four
  moons 1610, quotation fragment in Carlos's translation (W, Wikisource).

Buildings and wonders:
- BUILDING_HZ_SALVAGE_WHARF: general description; the Vasa guns raised in the 1660s (W, above).
- BUILDING_HZ_RECOMPRESSION_CHAMBER: the bends and recompression (memory, standard); Ernest Moir's medical airlock on
  the Hudson River tunnel around 1890 (memory - not on the hyperbaric page; reviewer to confirm, else drop the
  sentence).
- BUILDING_HZ_WINCHESTER_CATHEDRAL: begun 1079, longest medieval cathedral, beech raft over peat (W, "Winchester
  Cathedral"); Walker 1906-1911, six hours a day in darkness, 25,800 bags of concrete, 114,900 concrete blocks,
  Francis Fox, thanksgiving 15 July 1912, died in the 1918 epidemic, statue (W, "William Walker (diver)").
- BUILDING_HZ_CABLE_STATION: general description; Valentia, Heart's Content, Porthcurno as landing stations (W for
  Heart's Content and Porthcurno; Valentia memory, standard).
- BUILDING_HZ_CAPSTONE_FATHOM (Porthcurno Cable Station): first cable 1870, part of the UK-India link; up to 14
  cables between the wars; tunnels from June 1940, in use from May 1941; cable office closed 1970; engineering college
  1950-1993; museum (W, "Porthcurno"); the Eastern Telegraph Company as operator (memory, standard).
- BUILDING_HZ_SATURATION_COMPLEX: general description of saturation systems (memory, standard practice).
- BUILDING_HZ_SEALAB_II: 1965, off Scripps at La Jolla, 205 ft / 62 m, nearly twice as large as Sealab I, three
  teams of 15 days, Carpenter 30 days, Tuffy the dolphin (W, "SEALAB"); Bond "Papa Topside" (W); helium voices
  (memory, standard).
- BUILDING_HZ_OFFSHORE_SUPPLY_BASE: general description; Aberdeen, Stavanger, Esbjerg and Morgan City as supply ports
  (memory, standard).
- BUILDING_HZ_OIL_ROCKS: 39 km from shore, 86 km from Baku, oil 7 November 1949 at 1,100 m, sunken ships as
  foundations, over 200 km of roads on piles, about 5,000 workers in the 1960s-70s, nine-storey hostels, hotels,
  palace of culture, bakery, lemonade workshop, Guinness "first offshore oil platform" (W, "Neft Dashlari").
- BUILDING_HZ_AQUANAUT_STATION: general description of shallow habitats with wet porches (memory, standard).
- BUILDING_HZ_AQUARIUS_REEF_BASE: Conch Reef, 19 m, 8.7 km off Key Largo, built in Victoria, Texas, 1986, Virgin
  Islands, Florida Keys 1993, NOAA, FIU ownership October 2014, four scientists + two technicians, ten-day missions,
  three compartments, NEEMO since 2001 (W, "Aquarius Reef Base"); life-support buoy (memory).
- BUILDING_HZ_KRAKEN_MARE_SURVEY_STATION, BUILDING_HZ_EUROPAN_HYDROBOT_BAY: extrapolations; facts as Extraterrestrial
  Submersibles (Titan's seas about 180 degrees below zero: memory, standard - surface about 94 K).

Units:
- UNIT_HZ_HELMET_DIVER: standard dress, pump, lifeline (W "Standard diving dress" for the dress; the rest memory,
  standard); Royal Engineers at the Royal George from 1839 (W); Haldane's tables 1908 (W).
- UNIT_HZ_TITAN_SUBMARINE: proposed by Steven Oleson, Ralph Lorenz and colleagues; NIAC Phase I 2014 at Glenn; 500 kg
  dry; about 20 ft (6 m); about 900 W from radioisotope generators; Kraken or Ligeia Mare (W, "Titan Submarine").

Great people (gp_names_LA.tsv): William Walker 1869-1918, Haldane 1860-1936, Bond 1915-1983 (W); Siebe 1788-1872,
Charles Deane 1796-1848, Pasley 1780-1861, Thomson (Kelvin) 1824-1907, Cyrus Field 1819-1892, John Pender 1816-1896,
Guglielmo de Lorena (16th century) - memory, reviewer to confirm. Searched in `names_existing_r11.tsv`: none of the
ten is used (Halley, Smeaton, Cousteau, Brunel and Matthew Fontaine Maury are, so they are not repeated).

## 5. Re-homes (rehome_LA.tsv; manual verdicts - rehome_check.py cannot judge round-11 targets yet)

| type | from | to | verdict | why |
|---|---|---|---|---|
| UNIT_OFFSHORE_PLATFORM (core sea worker that builds only the Offshore Platform) | Plastics x99 | Offshore Engineering (provisional, x100-x133) | SAFE-LATER if the plan puts Offshore Engineering at x108 or earlier (d <= +9), else RISKY | the offshore platform is the subject of Offshore Engineering (the draft row proposes the move); the build BUILD_OFFSHORE_PLATFORM stays on Plastics, so the improvement simply waits for its builder |

Not proposed: the Deep Sea Lab, Underwater Hotel and Ocean Floor City (their techs are their true homes); the
Submarine Cable Ring (a project - never re-homed); the Offshore Platform improvement itself (improvements are not
re-homed by the tools).

## 6. Doubts

- Six of seven technologies are PROVISIONAL (see Plan status).
- Three quotations need the reviewer: Saturation Diving (a fragment of a Bond statement as quoted by Wikipedia - its
  original publication is unknown; replace with an honest epigraph if it cannot be found), Underwater Habitats
  (Cousteau, The Silent World, from memory - fallback "Man-in-Sea"), Offshore Engineering (the 1958 convention's
  Article 2(1): wording since confirmed on Wikisource, see factcheck_LA.md). The Submarine Cables message's second sentence
  (the Gloria line) is printed as usually quoted; the Helmet Diving quotation is an honest epigraph (a paper title).
- Memory facts worth a second look: Lake Nemi, Stenuit 1962, Moir's airlock, Dover-Calais 1851, the 1884 convention,
  Ekofisk 1969, the life-support buoy of Aquarius.
- Winchester Cathedral is a church as a World Wonder on a diving technology: its pedia is the diver's story. If the
  reviewer prefers a pure diving subject, swap it for "Royal George Salvage" ... but a salvage is not a building; I
  kept the cathedral.
- The Helmet Diver as a sidegrade sea worker: the AI may train it beside the Workboat (Modern); harmless.

## 7. For other batches

- Improvements (WN): a Cable Landing (coastal, commerce / trade route at Submarine Cables - the scout's idea), an
  Undersea Station (ocean improvement at Underwater Habitats, research), a Hydrothermal Vent sea resource (WM) if the
  spare Hydrothermal Vents is placed.
- Projects (JB): "Atlantic Cable" (team project, 1858 failure then 1866 success - the scout's idea; note the pack's
  PROJECT_HZ_SUBMARINE_CABLE_RING exists at Cloud Computing).
- Stories (EA-EC): Raise the Vasa (1663-65 guns, 1961 hull), the Royal George explosions at Spithead (1839-43), the
  1858 cable that died after three weeks, Piper Alpha and the safety case (told soberly), Tuffy the dolphin of
  Sealab II.
- Units: UR's Platform Supply Vessel "prefers" Offshore Engineering (provisional x100-133); with Bucket Dredger at
  x85-ish and Constructor Ship at x128 the window rule decides - not mine to move.
- Wonders: Heart's Content Cable Station (Newfoundland, 1866-1965) and Conshelf Two (Red Sea, 1963) are free subjects
  for PG / PA if they want them.
