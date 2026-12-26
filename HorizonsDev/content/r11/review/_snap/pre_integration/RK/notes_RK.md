# Batch RK - "the Kiln" (round 11 thread: ceramics and glass) - notes

Author `r11-rk`, 2026-11-28. **REVIEWED by r11-rev-t3 on the FINAL plan (`_workeview_RK.md` overrides this file where they differ):** Jingdezhen re-home withdrawn; Heat Shield Refit Bay moved to Regolith Glass; Ravenhead and the capstone trimmed; Marco Polo and Kao quotations verified; Crystal Palace panes = Chance Brothers'. Generator `_work\gen_rk.py` (ONE table; never hand-edit the XML; it imports
`_work\emit_rk.py`, which only writes and holds no names, numbers or texts), checker `_work\verify_rk.py`, fact check
`_work\factcheck_RK.md`. Scout page `content\r11\scout\kiln.md`.

## 1. The list (written first)

T = 7 `must` technologies (Sanitary Ceramics is a `spare` the plan has not placed: nothing written for it).
cost_col: plan where it has the row, else PROVISIONAL (era median of live techs, printed by the generator).

| # | technology (era) | cost_col | items |
|---|---|---|---|
| 1 | TECH_HZ_PORCELAIN_MAKING Porcelain Making (Medieval) | 48 (plan) | REG Dragon Kiln (BUILDING_HZ_DRAGON_KILN); re-home Imperial Kilns of Jingdezhen (TG) from Glazing |
| 2 | TECH_HZ_PLATE_GLASS Plate Glass (Renaissance) | 60 (plan) | REG Plate Glass Works (BUILDING_HZ_PLATE_GLASS_WORKS); WW Ravenhead Casting Hall (BUILDING_HZ_RAVENHEAD_CASTING_HALL) |
| 3 | TECH_HZ_OPTICAL_GLASS Optical Glass (Industrial) | 67 prov. | REG Optical Glassworks (BUILDING_HZ_OPTICAL_GLASSWORKS); WW Glass Hut of Benediktbeuern (BUILDING_HZ_BENEDIKTBEUERN_GLASS_HUT) |
| 4 | TECH_HZ_GLASS_FIBER Glass Fiber (Atomic) | 79 prov. | REG Glass Wool Plant (BUILDING_HZ_GLASS_WOOL_PLANT) |
| 5 | TECH_HZ_TECHNICAL_CERAMICS Technical Ceramics (Atomic) | 79 prov. | REG Ceramic Insulator Works (BUILDING_HZ_CERAMIC_INSULATOR_WORKS); WW Solar Furnace of Odeillo (BUILDING_HZ_SOLAR_FURNACE_OF_ODEILLO); capstone NW School of Ceramic Engineering (BUILDING_HZ_CAPSTONE_KILN) |
| 6 | TECH_HZ_THERMAL_PROTECTION Thermal Protection Systems (Information) | 92 prov. | REG Heat Shield Tile Plant (BUILDING_HZ_HEAT_SHIELD_TILE_PLANT, Earth); space REG Heat Shield Refit Bay (BUILDING_HZ_HEAT_SHIELD_REFIT_BAY); WW Arc Jet Complex (BUILDING_HZ_ARC_JET_COMPLEX) |
| 7 | TECH_HZ_REGOLITH_GLASS Regolith Glass (Nanotech) | 105 prov. | space REG Regolith Glass Fiber Mill (BUILDING_HZ_REGOLITH_GLASS_FIBER_MILL); space REG Habitat Glazing Works (BUILDING_HZ_HABITAT_GLAZING_WORKS) |

Counts: 9 ordinary (3 space), 4 World Wonders, 1 National Wonder (capstone), 0 units, 1 re-home, 12 great-people
names, 2 hints. By era: Medieval 1, Renaissance 2, Industrial 2, Atomic 4, Information 3, Nanotech 2. Effects and
gates: the generator table (each run prints one summary line per item).

| building | effect (one line) | gates |
|---|---|---|
| Dragon Kiln | +1 production, +3 gold, +2 culture, 1 Porcelain, air pollution 1 | Fine Clay; potters' / porcelain workshop line |
| Plate Glass Works | +3 production, +3 gold, 1 Glassware, air pollution 2 | Sand; glassblowers' workshop line |
| Ravenhead Casting Hall (WW) | +8 production, +6 gold, +3 culture (doubles), 2 Glassware, Plate Glass Works +2 gold, Great Engineer 2 | pop 6, Plate Glass Works |
| Optical Glassworks | +1 production, +1 gold, +5 research, Engineer slot, education 4 | Glassware; Optical Instrument Maker line |
| Glass Hut of Benediktbeuern (WW) | +12 research, +3 culture, +10 percent research, Optical Glassworks +2 research, Great Scientist 3 | pop 7, Optical Glassworks |
| Glass Wool Plant | +4 production, +3 gold, 1 Fiberglass, air pollution 3 | power, Sand, Factory |
| Ceramic Insulator Works | +3 production, +2 gold, +4 research, air pollution 2 | power, Fine Clay |
| Solar Furnace of Odeillo (WW) | +6 production, +14 research, +4 culture, +10 percent research, Ceramic Insulator Works +2 research, Great Scientist 3 | pop 9, Ceramic Insulator Works |
| School of Ceramic Engineering (capstone NW) | +4 research, +3 culture; every Dragon Kiln +1 gold +1 culture, Plate Glass Works / Glass Wool Plant +1 gold, Optical Glassworks / Ceramic Insulator Works +1 research, Heat Shield Tile Plant +2 research; Great Engineer 2; Tradition of the Kiln | 2 Dragon Kilns + 2 Plate Glass Works |
| Heat Shield Tile Plant | +5 production, +7 research, education 4 | Carbon Fiber; Jet Propulsion Laboratory or Rocket Fuel Refinery |
| Arc Jet Complex (WW) | +10 production, +20 research, +10 percent research, Heat Shield Tile Plant +3 research, Great Engineer 3 | power, pop 12, Heat Shield Tile Plant |
| Heat Shield Refit Bay (space) | +8 production, +10 gold, +4 research | - |
| Regolith Glass Fiber Mill (space) | +10 production, +12 gold, 1 Fiberglass | - |
| Habitat Glazing Works (space) | +3 happiness, +8 culture, +4 production | - |

## 2. Decisions

- **Plan state.** At the last generation (2026-11-28) `TECH_PLAN_R11.tsv` held two RK rows: Porcelain Making (x 55,
  cost_col 48, OR Crucible Steel) and Plate Glass (x 76, cost_col 60, OR Court Society). The other five are
  PROVISIONAL (era medians: Industrial 67, Atomic 79, Information 92, Nanotech 105). No `TECH_PLAN_R11.final`, no
  `weave\plan_by_thread_r11.tsv`. `gen_rk.py` reads the plan at every run: RE-RUN it once the plan is complete (prices
  follow automatically). No technology dropped, no spare placed. Tech strategy texts name only this batch's own
  items, never a neighbour technology (thread note 3).
- **Tradition.** `PROMOTION_HZ_TRADITION_KILN` is staged by NA, so the capstone carries the `FreePromoTypes` block
  (switch `USE_TRADITION`).
- **Resource gates (continuous, PRIMER 4.1).** Only live bonuses: Fine Clay (Dragon Kiln, Ceramic Insulator Works -
  as the live Porcelain Workshop and Jingdezhen), Sand (Plate Glass Works, Glass Wool Plant - as the Glassblower's
  Workshop), Glassware (Optical Glassworks - as the Optical Instrument Maker), Carbon Fiber (Heat Shield Tile Plant:
  reinforced carbon-carbon; Composites is the draft's `also`). Lose the resource and the building switches off.
  Building gates are construction-only and list the live replacement chains (Potter's Workshop / Porcelain Workshop
  -> Factory (Pottery) / Factory (Porcelain Wares) / Manufacturing District; Glassblower's Workshop -> Factory
  (Glassware) / Manufacturing District; Optical Instrument Maker / Camera Works -> Electronics Manufacturing
  District). The space buildings have no resource or building gate (a continuous bonus gate in an orbital city is a
  trap). Trade side: Dragon Kiln +1 Porcelain, Plate Glass Works +1 Glassware, Ravenhead +2 Glassware, Glass Wool
  Plant and Regolith Glass Fiber Mill +1 Fiberglass (live bonus, trade from Physical Chemistry).
- **What was searched, and what was missing (scout's doubts).** Registry `names_existing_r11.tsv` and every staged
  batch for porcel, ceram, kiln, glass, glaz, pott, faience, stoneware, tile, insulat, heat shield, ablat, regolith,
  fiber/fibre, lens, mirror, optic, brick, window, viewport, cupola, aerogel, furnace, sinter, odeillo, arc jet,
  benediktbeuern, jena, ravenhead, o'neill, kew, versailles. Live kiln / glass content: Faience Workshop, Glaze Maker,
  Imperial Kilns of Jingdezhen (TG, Glazing), Lime Kiln, Kilns of Dolni Vestonice, Glassblower's Workshop, Porcelain
  Workshop, Porcelain Tower, Glazier's Shop, Stained Glass Workshop, Murano Glassmakers, Optical Instrument Maker,
  Camera Works, Great Dorpat Refractor, Crystal Palace, Factory (Glassware / Porcelain Wares / Fiberglass), Carbon
  Fiber Plant, TAT-8, Display Windows (TP - so the draft's "Shop Windows" is taken), Glass Memory Vault, Viewport
  Media Wall, Aerogel Factory, Cislunar Aerogel Shielding, Ablative Hull Armour (BM), Laser Ablation Station.
  **Regolith Glass vs live content:** In-Situ Resources holds Regolith Sintering Works (FB4) and Sintered Regolith
  Kilns (RS), both LUNAR-only, production + the Sintered Regolith resource; Asteroid Bakeout Kilns (TO, orbital) bake
  water out of asteroids; Lunar Colonization holds the core Lunar Glass Factory (LUNAR-only, +2 production, -5 gold,
  1 Glassware); Lunar Regolith Smeltery (BZ) is metals; Regolith Casemates (BG) shielding; Regolith Print Yard (RS)
  printing. MISSING and now written: glass FIBRE and glass-glass composites from regolith, and WINDOW glass for
  habitats (SP-413's lunar window glass) - both for ORBITAL cities (CISLUNAR + SOLAR_SYSTEM), where nothing makes
  glass today. The scout's "Lunar Glassworks" was dropped (too close to the core Lunar Glass Factory); the Solar
  Furnace of Odeillo moved to Technical Ceramics (it is a 1969 Earth furnace for high-temperature materials; on a
  Nanotech technology it would be an anachronism). The Lunar Glass Factory is NOT re-homed: it is the Moon's first
  glass at Lunar Colonization and moving it later would only delay it.
- **Ownership.** RJ holds Royal Manufactories (Meissen, Sevres, Gobelins, Hall of Mirrors): RK takes no royal house.
  The French royal mirror-glass manufactory is named only in the Plate Glass pedia, as history; the Plate Glass wonder
  is the British Ravenhead casting hall instead (no royal house, no living firm's name). Versailles (core) holds the
  Hall of Mirrors. Fraunhofer, Ernst Abbe, Joseph Paxton, Charles Kao and Tang Ying are live great-person names: not
  repeated in `gp_names_RK.tsv`.
- **Capstone.** `BUILDING_HZ_CAPSTONE_KILN` "School of Ceramic Engineering" (Ohio State, 1894, Edward Orton Jr.) on
  Technical Ceramics (5th of 7). The draft's "Ceramic Engineering School" and the scout's "Department of Clay-Working
  and Ceramics" were replaced: the original department name could not be verified, so the display name says what the
  thing was. Prerequisites: 2 Dragon Kilns + 2 Plate Glass Works (neither obsoletes, so the prerequisite is never
  waived). Value 58.4 against the 1.5 x rule of 35.0 (1.7 x; trimmed once from 102 after the RP ruling in
  DECISIONS 10).
- **Units: none.** The scout's candidates are not honest thread units: Glazier Crew and Drain Layers (the latter on
  the unplaced spare) would be worker clones with no new role; ceramic armour is NA's tradition (the capstone grants
  it), not a unit; a re-entry capsule or spaceplane belongs to the unit batches (UE / UR) and `UNITS_PLAN_R11.tsv`
  holds nothing kiln-related. ROUND11_GUIDE 4.1 asks 2-3; the brief allows none - the coordinator may decide.
- **Re-homes (`rehome_RK.tsv`, 1 row).** Imperial Kilns of Jingdezhen (TG, World Wonder) Glazing -> Porcelain Making:
  `rehome_check_r11.py` VERDICT SAFE-LATER (nothing stranded), d +22.5 cost columns (a World Wonder, so d >= 10 is
  allowed), PROVISIONAL until the plan is final. Considered and NOT proposed: Crystal Palace (core) -> Plate Glass
  (SAFE-EARLIER d -7.5, but Plate Glass already has the Ravenhead wonder and Crystal Palace stands on Imperialism
  for good reason); Porcelain Workshop (core, Aesthetics) - the Porcelain resource and Jingdezhen's TechTypes depend
  on Aesthetics, d would be > +9 for an ordinary building; Lunar Glass Factory (see above); Factory (Fiberglass) (a
  core factory line).
- **No obsolescence.** No RK Earth building obsoletes, so the XR retirement rule does not apply. (A reviewer could
  retire the Dragon Kiln into Factory (Porcelain Wares) at Rapid Prototyping like the live potteries - XR would then
  have to fold it.)
- **Tech effects.** All seven empty: the whitelist effects are for the first three eras only, and Porcelain Making is
  Medieval.

## 3. Numbers

House rule at cost_col (`content\r8\cost_levels_r8.tsv` rule_REG / rule_NW / rule_WW). Values by
`tools\wonder_rebalance.py value()` (verify_rk.py prints them), per 1,000 hammers against the era median: Ravenhead
11.0 (Renaissance 4.07), Benediktbeuern 8.8 (Industrial 5.63), Odeillo 7.3 (Atomic 5.24), Arc Jet 5.5 (Information
3.49). Capstone 58.4 against 35.0. Wonder percent: +10 percent research on three wonders, as the Dome's Maragheh and
Principia (round 11 RZ) and the live Copernicus-era science wonders. Global effects are GlobalBuildingExtraCommerces
only (<= 3 per copy; precedent: RZ's Yerkes / Lingtai, round 7-8 capstones).

## 4. Space buildings and the round-9 caps (ROUND9_GUIDE 5; by hand and by verify_rk.py)

Map categories exactly CISLUNAR + SOLAR_SYSTEM; iHurryCostModifier 10000; ratings 1/1/1/1; iConquestProb 66; no food,
no per-citizen effect, no percent modifier, no trade route, no gate.

| building | era (caps) | commerce / cap | production / cap | happy + health / cap |
|---|---|---|---|---|
| Heat Shield Refit Bay | Information -> judged with the Nanotech caps (R11-SPACE) | 14 / 40 | 8 / 10 | 0 / 4 |
| Regolith Glass Fiber Mill | Nanotech | 12 / 40 | 10 / 10 | 0 / 4 |
| Habitat Glazing Works | Nanotech | 8 / 40 | 4 / 10 | 3 / 4 |

## 5. Sources (every historical claim; second-source check in `_work\factcheck_RK.md`)

Reference pages fetched on 2026-11-28 by fact-check helpers (three runs; raw findings copied into
`_work\factcheck_RK.md`). W = en.wikipedia.org/wiki/<title>.

- **TECH_HZ_PORCELAIN_MAKING** - W "Porcelain" (Eastern Han high-fired ware; whiteness and translucency by late Sui /
  early Tang; Xing ware), W "Jingdezhen" (renamed 1004 after the Jingde era), W "Johann Friedrich Boettger" (first
  European hard-paste specimen 1708, Tschirnhaus's Dresden laboratory), W "Insulator (electricity)" (porcelain the
  standard for high-voltage lines by the 1890s); de.W "Drehstromuebertragung Lauffen-Frankfurt" (1891, oil insulators).
  Quote: Marco Polo, Yule / Cordier 1903, Book II ch. 82 - VERIFY (memory; the page could not be fetched).
- **TECH_HZ_PLATE_GLASS** - fr.W "Bernard Perrot" (table casting shown to the Academie des sciences 2 April 1687,
  privilege 25 September 1688); W "Saint-Gobain" (Manufacture royale de glaces de miroirs, 1665; Saint-Gobain village
  1692); Grace's Guide "British Plate Glass Co" (Ravenhead, St Helens; casting hall; Pilkington 1901); W "Chance
  Brothers" (1832, first British cylinder sheet glass, French and Belgian workers, Smethwick); W "Glass tax" (Glass
  Duties Repeal Act 1845); W "The Crystal Palace" (293,000 panes - "about 300,000"); W "Collodion process" (Archer,
  published 1851). Quote: 1 Corinthians 13:12, KJV.
- **TECH_HZ_OPTICAL_GLASS** - de.W "Fraunhofer-Glashuette" and W "Joseph von Fraunhofer" (abbey secularised 1803,
  Utzschneider bought it 1805 and set up glassworks; Guinand left 1814; Fraunhofer head of grinding 1809, of the
  whole works 1811; lines 1814); W "Otto Schott" (Jena 1884 with Abbe and Zeiss; borosilicate glass 1887-1893).
  Petzval's lens (1840) from general knowledge (not re-checked; the text names no date). Quote: Galileo, Sidereus
  Nuncius, Carlos translation 1880, Wikisource "The Sidereal Messenger" - verified.
- **TECH_HZ_GLASS_FIBER** - W "Games Slayter" (Owens-Illinois from 1931, glass wool, Owens-Corning formed 1938); W
  "Narinder Singh Kapany", W "Harold Hopkins (physicist)" (Nature 173, 1954, "A flexible fibrescope, using static
  scanning"); Kao and Hockham 1966 (general knowledge; W "Charles K. Kao"). Quote: title of Kao's Nobel Lecture, 8
  December 2009 - VERIFY capitalisation (nobelprize.org refused the helper).
- **TECH_HZ_TECHNICAL_CERAMICS** - W "Ferrite (magnet)" (Kato and Takei, Tokyo Institute of Technology, 1930); W
  "Barium titanate" (Westinghouse 1940, wartime mica shortage; von Hippel 1945); W "Uranium dioxide" (a ceramic;
  sintered pellets); W "Nernst lamp" (1897, zirconia-yttria rod); de.W "Emil Baur" (1937 publication with Preis on
  solid-electrolyte fuel cells); W "Edward Orton Jr." (Ohio State 1894). Alumina spark-plug insulators: general
  knowledge (no date in the text). Quote: Wedgwood's 1782 paper title as cited in W "Wedgwood scale" (doi
  10.1098/rstl.1782.0021).
- **TECH_HZ_THERMAL_PROTECTION** - W "Atmospheric entry" (Allen and Eggers, NACA Ames, blunt body 1951; published
  1958); W "Mercury spacecraft" (ablative shield of fiberglass layers; first US flights 1961-62); W "STS-1" (12 April
  1981); W "Space Shuttle thermal protection system" (about 24,300 tiles, silica LI-900, RCC on nose cap and wing
  leading edges); W "Buran (spacecraft)" (only flight 15 November 1988, about 38,000 tiles). Quote: J. F. Kennedy,
  Rice University, 12 September 1962, Wikisource "We choose to go to the Moon" (prints "25 thousand").
- **TECH_HZ_REGOLITH_GLASS** - W "Gerard K. O'Neill" (lunar material as raw material for colonies; The High Frontier
  1976); NASA SP-413 (1977) ch. 4, settlement.nss.org/75SummerStudy/Chapt4.html (window glass from lunar materials;
  silica abundant on the Moon); esa.int "Building a lunar base with 3D printing" (31 January 2013, 1.5-tonne block,
  simulated lunar material). The 1980s anhydrous-glass strength studies (Blacic, Los Alamos) are named without a
  name in the text: not re-checked. Quote: SP-413 ch. 4 - verified.
- **BUILDING_HZ_DRAGON_KILN** - W "Dragon kiln" (origins possibly Shang, early ones 5-12 m; over 135 m by the early
  12th century; saggars and side stoking are standard descriptions of the type).
- **BUILDING_HZ_PLATE_GLASS_WORKS** - general description of cast plate making (casting table, roller, annealing,
  grinding, polishing; steam-driven polishing later) - general knowledge, no dates or names claimed.
- **BUILDING_HZ_RAVENHEAD_CASTING_HALL** - Grace's Guide "British Plate Glass Co" (Ravenhead; "Britain's largest
  industrial building", nicknamed the "cathedral"; incorporation by Act; taken over by Pilkington 1901). The often
  quoted dates 1773 (Act) and 1776 (first casting) and the hall's size could not be confirmed, so the text says "the
  1770s" and gives no size.
- **BUILDING_HZ_OPTICAL_GLASSWORKS** - general description (single-pot melts, stirring, slow cooling, sorting by
  refractive index and dispersion, glass catalogues as Schott's) - no dates claimed.
- **BUILDING_HZ_BENEDIKTBEUERN_GLASS_HUT** - de.W "Fraunhofer-Glashuette", W "Joseph von Fraunhofer" (dates as for
  Optical Glass; Fraunhofer there 1807-1819; the hut is a museum, listed monument).
- **BUILDING_HZ_GLASS_WOOL_PLANT** - general description (steam / air blowing, rotary spinner, platinum bushings for
  continuous filament) - general knowledge, no dates or names claimed.
- **BUILDING_HZ_CERAMIC_INSULATOR_WORKS** - general description; W "Insulator (electricity)" (porcelain line
  insulators), W "Ferrite (magnet)"; alumina spark plugs and steatite valve bases from general knowledge.
- **BUILDING_HZ_SOLAR_FURNACE_OF_ODEILLO** - W "Odeillo solar furnace" (built 1962-1968, opened 1969; 1 MW; 63
  heliostats; 9,600 mirrors in the parabola; up to 3,500 C; materials research and aerospace testing; Trombe; Meudon
  1946, Mont-Louis 1949).
- **BUILDING_HZ_CAPSTONE_KILN** - W "Edward Orton Jr." (1863-1932; 1894 first director of ceramics at Ohio State,
  "the first ceramic engineering school in the United States"; Orton cones; ACerS 1898, first secretary 1899-1917).
- **BUILDING_HZ_HEAT_SHIELD_TILE_PLANT** - W "Space Shuttle thermal protection system" (about 24,300 unique tiles
  individually fitted; LI-900 silica; RCG black / white coatings; RCC).
- **BUILDING_HZ_ARC_JET_COMPLEX** - W "Ames Research Center" (Interaction Heating Facility, over 60 MW; Arc Jet
  Complex on the National Register of Historic Places 2017); W "Atmospheric entry" (ablative materials tested at the
  Ames Arc Jet Complex; Allen and Eggers 1951). The text claims no founding year and no named programme.
- **BUILDING_HZ_HEAT_SHIELD_REFIT_BAY**, **BUILDING_HZ_REGOLITH_GLASS_FIBER_MILL**, **BUILDING_HZ_HABITAT_GLAZING_WORKS**
  - extrapolations (60-110 words); real points only: O'Neill's habitat windows with outside mirrors (The High
  Frontier), lunar glass fibre and glass-glass composites (1980s studies), basalt-like melting of regolith.
- Great-people dates (`gp_names_RK.tsv`): general knowledge; Orton's from W "Edward Orton Jr."; Slayter's from W
  "Games Slayter" (page read; years not re-checked).

## 6. For other batches

- WM (map resources): a "Regolith Glass" space trade good was the scout's idea; RK uses the live Fiberglass and
  Glassware instead. Kraak Porcelain (export porcelain, trade goods at Porcelain Making) is a fair WM candidate.
- NA: the Tradition of the Kiln (ceramic armour) is already there; a "Heat-Shielded" promotion for space / air units
  (scout) would fit NB.
- EA-EC stories: "The Porcelain Secret" (Boettger held at Dresden, 1708-1710) - but Meissen is RJ's house; the
  Odeillo furnace's first light; the Shuttle tile count.
- JB projects: none.

## 7. Doubts / for the coordinator

- Five technologies PROVISIONAL (prices move when the plan lands; re-run `gen_rk.py`).
- Units: none written (see section 2); ROUND11_GUIDE 4.1 asks 2-3.
- The capstone's display name "School of Ceramic Engineering" is descriptive (original department name unverified).
- Two quotes marked VERIFY (Marco Polo / Yule; Kao's lecture title capitalisation).
- Heat Shield Refit Bay sits on an Information technology: few orbital cities exist that early, so it mostly pays
  later; acceptable as the brief puts space buildings on Thermal Protection Systems.
