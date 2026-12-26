# Review of batch BR "Lodes" (round 9) - 2026-11-15

**ACCEPTED WITH CHANGES.** The engine design stands on the source: placement on new maps, improvements that exist
only on their resources, the x5 / one-fifth worker rule, RawVicinity buildings and the unit merge entries are all
confirmed (section 1-2). Three buildings repeated a live or round-9 subject and were given new subjects; six text
facts were corrected; `prospectors_BR.md` was completed where a programmer would have had to ask.

Final runs (after the changes): `gen_br.py` rewritten all files; `verify_br.py` "BR CHECK: 0 problems";
`validate_r9.py staging\BR` "ERRORS: 0 WARNINGS: 14" (all 14 = bonus NIFs not yet painted, R9-A2, expected);
`names_r9.py --batch BR` "0 clash(es)"; simulator re-run (below) identical to the author's.

## 1. Engine claims re-derived (read in `engine\c2c\Sources` by the reviewer)

| claim | verdict |
|---|---|
| New maps: `addBonuses` (CvMapGenerator.cpp 563-593) walks orders 0-15 over `GC.getMapBonus` = every bonus with `iPlacementOrder > -1` (CvGlobals.cpp 3096-3101); count = `calculateNumBonusesToAdd` 1003-1037; plots via `placeBonusWithCluster` -> `canPlaceBonusAt` 40-131 -> `CvPlot::canHaveBonus` 2772-2855 | confirmed |
| `canHaveBonus`: no bonus yet and `isPotentialCityWork` (any non-water plot in the 37-cross, 6184-6204); feature not `bNoBonus`; terrain OR (feature AND feature-terrain); relief: hills -> bHills, `isAsPeak` (peak or a feature with `bCountsAsPeak`) -> bPeaks, `isFlatlands` (= PLOT_LAND, 6531) -> bFlatlands; coastal; river; min area; latitude; `isMapCategory` (CvGameCoreUtils.h 385-404, empty list on either side passes) | confirmed; `bFlatlands 1` is required, as staged. Addition: plots whose feature `bCountsAsPeak` would refuse ours (none of the space features has it) |
| Spacing: class range only against the same class, own range outside it, same area only; MISC range 0 | confirmed (canPlaceBonusAt 67-129) |
| "Ours come after round 7's 17 in index order" (BR_STAGE1 1) | **differs**: module files are enumerated with `FindFirstFile` (CvXMLLoadUtilitySetMod.cpp 265), i.e. alphabetically on NTFS, so `Horizons_BR_*` loads before `Horizons_TR_*` / `_WI_*` and the 14 get indices BEFORE round 7's 17 inside order 9. Harmless: TR is Earth-only, WI on body terrains, MISC has no class range, and the only live resources that share space plots (P2K's Metallic Asteroid, Organic Volatiles) load earlier (Pepper2000 precedes Horizons in the MLF). Only the per-seed random sequence of later resources shifts - same distributions. The simulator appends candidates last and so cannot show this; its "0 changed cells" is right for distributions |
| An improvement valid only through `BonusTypeStructs` cannot exist on a plot without its resource | confirmed: `canHaveImprovement` (CvPlot.cpp 2874-3066) sets validity from the bonus only via `getBonusType(eTeam)` (2911, 2961-2972: the resource as the TEAM sees it, so not before the reveal tech either); every other validator (terrain, hills, fresh water, river side, feature, obsolete bonus) is absent from our XML; the AI loop only considers builds that `player.canBuild` accepts (CvWorkerService.cpp 169-194) |
| Worker valuation: 10 F + 8 P + 6 C; with a visible resource x5 for an improvement that trades it, one fifth otherwise, for the candidate and for what stands; replace only if better | confirmed: `OutputRatios::CalculateOutputValue` (static weights 10/8/6), `CvValueService::CalculateCityPlotValue`, `CvCityAI::AI_findBestImprovementForPlot` 10111-10237. "Visible" = active (human) team's view (`CvPlot::getVisibleBonusState` 11820-11851) - confirmed. Build `iTime` must be under 10000 (`GetFastestBuildForImprovementType` starts at 10000): ours 2500-4000 |
| `RawVicinityBonus`: city plot, or a plot of `plotCity(i < getNumCityPlots())` with the resource and `getOwner() == city owner`, or an active building providing it; no tech, improvement, route | confirmed (CvCity.cpp 20921-20988, construct test 2872, continuous check 20493). Addition: the answer is cached per city and cleared only in `doVicinityBonus` each city turn (21068-21079) - a resource placed by Python enables the building from the next turn |
| Trickle: `CvPlot::doBonusDiscovery` | confirmed (CvPlot.cpp 687-799) and quantified in `prospectors_BR.md` 4 - it is new to open space and not small in a big empire (see "for the coordinator") |

## 2. Unit merge entries (the three space workers)

`zDepend_Horizons_BR_CIV4UnitInfos.xml` has exactly batch OT's installed shape: `Type`, `Builds`, `FormationType`
`FORMATION_TYPE_DEFAULT`, nothing else. Proven from the loader:
* A module entry whose Type exists is read into a new object, `copyNonDefaults(aInfos[pos])` fills its defaults from
  the CURRENT object, and it replaces it (CvXMLLoadUtilitySet.cpp 1631-1643). The current object already holds every
  earlier merge, so the order of OT, WI, NS and BR does not matter.
* `Builds`: `CopyNonDefaultsFromVector(m_workerBuilds, old)` (CvUnitInfo.cpp 5334; CvXMLLoadUtility.h 679-691) pushes
  every old build the new list lacks: a UNION. BR's entry keeps OT's four builds, WI's three, P2K's own.
* `FormationType`: read leaves it empty when absent (4362); copied back only when it equals the default string (5854)
  - restated, as OT.
* The tags a sparse unit entry loses (`CivilizationNames`, `ExtraHoverText`, `iAttack/DefenseCombatModifier`; memory
  note c2c-merge-entry-losses, no copy line for `m_iAttackCombatModifier` in copyNonDefaults - re-read): the three P2K
  entries (P2K_CIV4UnitInfos.xml 2484 / 2594 / 2718) carry none of them. Nothing is lost.
Not provable from source, for the game test: that the builds appear in the three units' build lists (BR-G5).

## 3. Yield rule (parity) - re-run and hand checks

`verify_br.py` C4: every resource 100-125 percent of the best live improvement of its terrain at every cost column
from its reveal to 137. `live_space.py` reads every installed `*CIV4ImprovementInfos.xml` (core, modules), keeps the
non-military, non-graphical improvements with a `TerrainMakesValid` on that space terrain, sums base + every
`TechYieldChange` whose tech's cost column is <= c. No live building, civic or trait gives an
`ImprovementYieldChange` to any of these improvements (grep of all live XML: none), so the comparison is not skewed.
Hand checks from the live XML:
* col 104, ORBIT: Space Station LV3 (3,3,3) = 72; Platform (0,3,5) + Arc (0,1,3) = 80 -> 1.11. Matches "104:80/72".
* col 121, CISLUNAR: Solar Array (0,5,5) + AP (1,0,0) + PS (0,0,1) + SO (0,1,1) + OM (4,4,4) = (5,10,11) = 196 (habitat
  cluster 60, expansion module 54); Depot (0,3,4) + AP + OM (0,7,7) + SO (0,1,1) = (1,11,12) + Lagrange (0,2,2) = 198.
  Matches "121:198/196".
* col 133, OUTER: Arcology Moon (4,11,10) + Artificial Planets (2,4,3) = (6,15,13) = 258 (concentrator 196,
  archipelago 184); Trojan Mining Station (0,8,3) + PM + MA + SL + APL = (1,21,13) + Swarm (0,3,1) = 286. Matches.
Limits (not faults): plots with a feature (asteroids, ring, small moon, sednoid, Oort) are compared as plain terrain;
the feature improvements there (Asteroid Mine, Paraterraformed Asteroid, Jovian Lunar Base / Arcology) are weaker
than the parity values at the columns in question, so ours replacing them is no loss. When the HUMAN cannot see the
resource, an AI city compares ours and the live one at plain value; ours alone may then be below the live one, so the
AI keeps the live improvement there - no flip-flop, only no hook-up.

## 4. Simulation

Re-ran `_work\sim\run_sim.py 0 1-12 duel12` (51 s) and `3 1-12 std12` (133 s), single core: identical to the
author's (live resources 118 x 12 seeds, 0 changed cells; copies Duel 1-3, Standard 2-4 per resource). A reviewer
wrapper (scratch, read-only, on the same port) tallied where every copy lands, 12 Duel + 12 Standard maps:
* terrain: always the resource's own space terrain - never Earth, the Moon, a planet or a major moon (those are other
  terrains; the map category is a second lock).
* features: open-space plots carrying a feature CAN receive ours (no feature is `bNoBonus` except the two space
  natural wonders). Standard: 36 of about 590 copies on feature plots (Oort cloud 29, planetary ring 4, asteroids 2,
  sednoid 1); Duel: 34 of about 375 (Oort 20, asteroids 9, ring 2, sednoid 2, small moon 1). Scattered-Disc Object,
  Heliopause and Gravitational Focus stand on an Oort-cloud plot a third of the time. So "never on a moon" holds for
  body terrains but not for the SMALL_MOON / SEDNOID features (about one copy in 250). XML cannot exclude a feature
  for a bonus. `prospectors_BR.md` now prefers featureless plots for the guaranteed copy; new maps: for the
  coordinator.
* Player's Large map: re-derived from the final T values with the engine formula: 1-2 / 1-2 / 1-2 / 1-2 / 2-3 / 1-2 /
  1-2 / 1-2 / 2-3 / 2-3 / 2-3 / 4-5 / 2-3 / 3-4, total 24-38 - as `prospectors_BR.md` says.
* Note: the simulator's live bonus table (`content\r7\bonus_probe\bonuses.tsv`) is round 7's snapshot.

## 5. What I changed (all through `_work\br_table.py` -> `gen_br.py`, plus two documents)

* Trojan Assay Office -> **Trojan Claims Survey** (`BUILDING_HZ_TROJAN_CLAIMS_SURVEY`): BE staged "Orbital Assay Office"
  (assay offices are BE's theme, decision 12). New subject on Self-Replicating Machines: self-copying prospector craft
  charting the swarm (the 1980 NASA study). Same class, cost 7505, +30 gold +10 research.
* Centaur Ice Depot -> **Centaur Tholin Works** (`BUILDING_HZ_CENTAUR_THOLIN_WORKS`): the live Comet Cistern (round 3,
  same technology Kuiper Belt Exploration, both categories) is the same thing - a captured icy body tapped for water,
  air and farms. New subject: the red tholin crust of centaurs fed to soil bacteria (Sagan and Khare 1979; Stoker et
  al. 1990). Same cost 5255, +5 food +5 production +2 health.
* Transfer Window Office -> **Corridor Toll House** (`BUILDING_HZ_CORRIDOR_TOLL_HOUSE`): selling route plans and
  timetables was BE's Trajectory Breeding Office; re-angled to the place (the toll and traffic order of one crossing).
  Same cost 5655, +35 gold, trade routes +3 percent; Strategy unchanged (still names the trajectory-route condition).
* Lagrange Point pedia: "colonies at L5 ... mass drivers" -> "at L4 or L5 ... an electromagnetic launcher, the machine
  soon called the mass driver" (the 1974 article says "L4 and L5" and "transport linear accelerator").
* Low-Energy Corridor pedia: "Lo and Ross called the web the Interplanetary Transport Network" -> Lo called it the
  Interplanetary Superhighway, Ross the Interplanetary Transport Network.
* Earth Trojan pedia: 2020 XL5 "confirmed in February 2022" -> "found in December 2020, confirmed as a Trojan in
  February 2022".
* Jupiter-Family Comet pedia: Rosetta "orbited it from August 2014" -> "accompanied it" (arrival 6 August, orbit from
  10 September).
* Scattered-Disc Object pedia: "made mostly of water ice" -> "rock and ice under frosts of methane and nitrogen" (Eris'
  density about 2.4 g/cm3: mostly rock).
* Derelict Heritage Survey pedia: Vanguard 1 is not in the graveyard orbit -> "Lower down, Vanguard 1 ...".
* `notes_BR.md`: the three table rows and a review pointer. `prospectors_BR.md`: section 1 made binding (the guarantee
  in the shared code for whichever question places the 14; how round 9 avoids asking in the same turn as round 7, with
  the engine lines; a case table), 3.2 featureless plots first and "never a city plot" stated, 3.4 the texts, new 3.5
  order of work, 4 the next-turn rule for the buildings and the trickle estimate, tests P4 rewritten, P6-P7 added.
Not changed: numbers (no culture percent in the batch, decision 13's trims do not apply; no "by review" warning);
the other eleven buildings (checked against live buildings on their technologies and against BZ, BI, BS, BE, BX:
Geostationary Power Relay is a receiver beside BZ's Slot Exchange, BX's Glaser's Powersat and the live Phased-Array
Power Transmitter; Comet Water Works and Cryovolatile Works keep their local-use angle beside BI's Comet Tanker Yard
and Volatile Cracking Plant and BZ's Terraformers' Ice Wharf (export); Carbon Feedstock Works is local feedstock
beside BE's Carbon Wharf (imported carbon); Derelict Heritage Survey is heritage beside BM's Debris Catalogue Office).

## 6. Fact checks (claim - source - verdict)

* GEO 35,786 km; Clarke, Wireless World, October 1945; Syncom 3 1964 - en.wikipedia Geostationary orbit - true.
* Glaser 1968, power satellite in geosynchronous orbit beaming microwaves; Science 22 Nov 1968 - Wikipedia
  Space-based solar power (orbit, microwaves, 1968) and BX's checked text (Science) - true.
* Lagrange 1772 found L4 / L5 - BZ's checked text and common sources - true.
* O'Neill, Physics Today, September 1974, colonies at L4 / L5 supplied from the Moon by an electromagnetic launcher -
  nss.org full text of the article ("The L4 and L5 ... libration points", "transport linear accelerator") - corrected
  as above. L5 Society founded and incorporated 1975, named after L4 / L5 - Wikipedia L5 Society - true.
* Kordylewski reported clouds at L5 in 1961; Slíz-Balogh, Barta, Horváth, MNRAS 2018 / 2019, polarimetry supports
  L5 - Wikipedia Kordylewski cloud - true ("support", not "proved", as written).
* 2006 RH120 a few metres, in Earth orbit 2006-2007; 2020 CD3 found 15 February 2020 (Catalina / Mount Lemmon),
  captured since about 2018; 2024 PT5 found 7 August 2024, 7-13 m, captured 29 September - 25 November 2024, a
  "temporarily captured flyby" that never completes a revolution - Wikipedia Minimoon; de la Fuente Marcos, RNAAS 8,
  224 (2024) - true.
* Graveyard orbit "a few hundred kilometres" above GEO, set by guidelines - Wikipedia Geostationary orbit (more than
  200 km) - true. Vanguard 1 launched 17 March 1958, oldest artificial object in orbit, MEO 654 x 3,969 km - Wikipedia
  - true (text corrected not to place it in the graveyard).
* ITN: Lo "Interplanetary Superhighway", Ross "Interplanetary Transport Network" (American Scientist 2006); Oterma;
  Koon, Lo, Marsden, Ross, Chaos 2000; Genesis 2001 to Sun-Earth L1 and back - Wikipedia ITN - corrected (names).
* 3200 Phaethon discovered 11 October 1983 in IRAS data, parent of the Geminids, suspected dead / rock comet -
  Wikipedia - true.
* Hayabusa2 capsule 6 December 2020 (Australia); OSIRIS-REx capsule 24 September 2023, Utah Test and Training Range;
  hydrated minerals and organics - JAXA / Wikipedia OSIRIS-REx / search - true.
* 2010 TK7 found by WISE (October 2010), Earth Trojan published July 2011, about 300 m; 2020 XL5 found December 2020,
  Santana-Ros et al., Nature Communications, February 2022, about 1.18 km, L4, at least 4,000 years - Wikipedia -
  corrected (dates) as above.
* 588 Achilles, Max Wolf, 22 February 1906, first Jupiter Trojan; more than 15,000 known - Wikipedia - true ("more
  than ten thousand").
* Lucy launched 16 October 2021, Trojan encounters 2027 (Eurybates) - 2033 (Patroclus) - Wikipedia - true.
* 2060 Chiron, Kowal, 1 November 1977; brightening 1988, coma 1989; centaurs from the Kuiper belt, removed within
  millions of years - Wikipedia - true. Chariklo's rings 2014 (Braga-Ribas et al., Nature) - author's source,
  consistent with Wikipedia Chiron's note on Chariklo's rings - kept.
* 67P found 1969 (September); Rosetta arrived 6 August 2014, Philae 12 November 2014, end 30 September 2016; water
  outgassing and organics in the dust; Jupiter-family, 6.4 years - Wikipedia - true (verb corrected).
* Eris on images of 21 October 2003, announced 29 July 2005; IAU August 2006; methane and nitrogen ice; density about
  2.4 g/cm3, largely rock - Wikipedia - corrected as above.
* Eshleman, Science 205, 1133-1135, 14 September 1979, lens for observation and interstellar communication; focus
  from about 550 AU on a focal line; Maccone's FOCAL proposed to ESA 1993, book Springer 2009 - search results
  (Science citation, Centauri Dreams) - true.
* Voyager 1 heliopause 25 August 2012 at about 121 AU, plasma density jump; Voyager 2 5 November 2018 at about 119 AU -
  Wikipedia Heliopause - true. Interstellar Probe study led by Johns Hopkins APL, NASA-funded, 2019-2021 - EGU 2019 /
  2021 abstracts - true.
* New texts: NASA/ASEE summer study, University of Santa Clara, 23 June - 29 August 1980, "Advanced Automation for
  Space Missions", eds. Freitas and Gilbreath (NASA CP-2255, 1982), self-replicating lunar factory - lunarpedia / NSS
  PDF / NTRS - true. Tholins named by Sagan and Khare, Nature 1979; centaur spectra suggest tholins; Stoker (NASA Ames),
  Boston, Mancinelli, Segal, Khare, Sagan, "Microbial metabolism of tholin", Icarus 85 (1990): soil bacteria use
  tholins as sole carbon source - Wikipedia Tholin, Zenodo copy of the paper - true.

## 7. For the coordinator

1. **The trickle** (`prospectors_BR.md` 4): engine discovery on worked plots is new to open space; in the player's
   empire it may add about ten copies of each cislunar kind per hundred turns at 100 percent speed. Not damped by any
   XML of this batch. Accept, and measure in P7 / BR-G7.
2. **Feature plots on new maps**: about one copy in twelve lands on an Oort / ring / asteroid / sednoid / small-moon
   plot (one in 250 on a small moon or sednoid). Accept, or a later-round `afterGeneration` step in the Sol script
   that moves BR copies off SMALL_MOON / SEDNOID plots.
3. The round's Python owner must change round 7's `_doProspect` to call the guarantee for the 14 (now binding in
   `prospectors_BR.md` 1) - a change to installed round-7 Python.
4. Validator: no fault found. BR_STAGE1.md 1's index-order sentence is wrong (section 1 above), harmless.
5. "Corridor Toll House" contains the live core "Toll House" (not an exact clash, a different era); rename if wanted.

## 8. Game tests, in this order (after round 8's session has released the game)

| # | test | pass |
|---|---|---|
| BR-G1 | load the mod with the batch | no XML error in `xml.log` / `Xml_MissingTypes.log`; 14 bonuses in `GC.getNumMapBonuses()`; art defines resolve (or the stand-in NIFs of notes "Art defines") |
| BR-G1b | the three workers | Solarsail, Magsail and Nanoworker list the 11 BR builds AND still OT's four (Habitat Outpost / Cluster / Archipelago, Mirror Swarm) and WI's (Replicator Mine, Ice Borehole, Dune Quarry on Magsail / Nano) |
| BR-G2 | glyphs, row 13 (index -100 ... -87), both font sizes: city bar, pedia list, a help line | the 14 signs show, no live sign moved; else `USE_GLYPH_FALLBACK = True` and regenerate |
| BR-G3 | new Sol maps, Duel and Standard, 3 seeds each | copies per resource in the simulated range (Duel 1-3, Standard 2-4); every copy on its own space terrain, none on Earth or a body terrain; P2K space resources in their usual range |
| BR-G4 | pictures: each resource alone, with its improvement, on an Oort / asteroid feature plot; default zoom and close | no slab, nothing hidden inside the feature model, readable on black |
| BR-G5 | worker on a resource plot (WorldBuilder: place a Lagrange Point in a habitat's radius over a Space Solar Array) | the build is offered only there; an automated worker replaces the array with the Lagrange Depot; nowhere else a BR improvement; with an orbital trajectory route the city `hasBonus` |
| BR-G6 | buildings | the resource on an owned radius plot: the building is offered from the next turn; on an unowned plot: not; after `setBonusType(-1)`: disabled at the next turn |
| BR-G7 | the player's save (`prospectors_BR.md` 5, P1-P7) | the question comes once to the human (or round 7's first, P4); 24-38 copies; one of each near an orbital city, featureless and owned where possible; reload keeps them; turn time unchanged; P7's 50-turn trickle logged |
