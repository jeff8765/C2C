# Batch BR "Lodes" (round 9 "Firmament") - notes

The first map resources of open space, their tile improvements and one building each. Research and the decisions
behind it: `content\r9\BR_STAGE1.md` (Stage 1) and `content\r9\DECISIONS_R9.md` 11. Everything is written by
`_work\gen_br.py` from the one table `_work\br_table.py`; never hand-edit the XML. Check: `python _work\verify_br.py`
(batch rules, parity table); validator: `python content\r9\tools_wip\validate_r9.py staging\BR`.

## What is in the batch

### 14 resources (`BONUS_HZ_*`, `BONUSCLASS_MISC`, order 9, `bFlatlands 1`, no latitude, zone map category)

| name | terrain | reveal = trade (cost col) | tile F/P/C | own | iTilesPer / range | copies Duel / Standard (simulated, 12 maps each) |
|---|---|---|---|---|---|---|
| Geostationary Arc | ORBIT | Orbital Solar Power (104) | 0/1/3 | - | 280 / 6 | 2 / 2-3 |
| Lagrange Point | CISLUNAR | Mass Driver (101) | 0/2/2 | - | 1400 / 3 | 2-3 / 4 |
| Minimoon | CISLUNAR | In-Situ Resources (101) | 0/3/0 | - | 1400 / 3 | 2-3 / 4 |
| Graveyard Orbit | CISLUNAR | Orbital Debris Remediation (119) | 0/2/1 | - | 2100 / 3 | 2 / 3 |
| Low-Energy Corridor | OUTER | Astrogation Constellation (114) | 0/0/3 | - | 1000 / 4 | 2-3 / 4 |
| Extinct Comet | INNER | Comet Harvesting (117) | 1/1/0 | +1 health | 2500 / 3 | 2-3 / 4 |
| Carbonaceous Asteroid | INNER | Asteroid Extraction (119) | 1/2/0 | +1 health | 2500 / 3 | 2-3 / 4 |
| Earth Trojan | INNER | Nanomining (115) | 0/2/1 | - | 7400 / 8 | 1-2 / 2 |
| Trojan Swarm | OUTER | Self-Replicating Machines (121) | 0/3/1 | - | 1100 / 3 | 2-3 / 4 |
| Centaur Planetoid | OUTER | Kuiper Belt Exploration (112) | 1/1/1 | +1 health | 1100 / 3 | 2-3 / 4 |
| Jupiter-Family Comet | OUTER | Fusion Spacecraft (126) | 1/1/1 | +1 health | 1100 / 3 | 2-3 / 4 |
| Scattered-Disc Object | TNO | Planet Scouting (130) | 1/2/0 | - | 220 / 3 | 2-3 / 4 |
| Gravitational Focus | TNO | Gravitational Lensing (129) | 0/0/4 | +1 happiness | 650 / 6 | 1-2 / 2 |
| Heliopause | TNO | Interstellar Precursors (120) | 0/0/3 | +1 happiness | 260 / 3 | 2 / 3-4 |

Simulation: `_work\sim\run_sim.py` (a copy of round 7's wrapper around `content\r7\bonus_probe\sim_bonus.py`, which
runs the real C2C_Sol script in the stub and ports the DLL placement; read-only, output here):
`sim_duel12_check.txt`, `sim_std12_check.txt` - **live resources compared 118 x 12 seeds, changed cells: 0** on both
sizes. On the player's WorldBuilder map the Prospectors' formula gives 24-38 copies in all (`prospectors_BR.md`).

### 11 improvements (`IMPROVEMENT_HZ_*`, one `BUILD_HZ_*` each; valid ONLY on their resources)

| improvement | resources | tech (cost col) | base F/P/C | at the capstone | build work / gold | model (live, as OT) |
|---|---|---|---|---|---|---|
| Geostationary Platform | Geostationary Arc | Orbital Solar Power (104) | 0/3/5 | 2/18/21 | 3000 / 500 | Starbase 0.3 |
| Lagrange Depot | Lagrange Point | Mass Driver (101) | 0/3/4 | 2/43/44 | 2500 / 400 | Starbase 0.2 |
| Capture Rig | Minimoon | In-Situ Resources (101) | 0/4/3 | 2/46/42 | 2500 / 400 | core mine 0.6 |
| Salvage Tender | Graveyard Orbit | Orbital Debris Remediation (119) | 1/11/11 | 2/44/44 | 3000 / 500 | Starbase 0.15 |
| Corridor Beacon | Low-Energy Corridor | Astrogation Constellation (114) | 0/1/6 | 1/21/42 | 2500 / 400 | lighthouse 0.6 |
| Asteroid Processing Rig | Extinct Comet, Carbonaceous Asteroid, Earth Trojan | Nanomining (115) | 0/3/3 | 2/33/27 | 3000 / 500 | core mine 0.8 |
| Volatile Extraction Rig | Centaur Planetoid, Jupiter-Family Comet | Kuiper Belt Exploration (112) | 1/2/2 | 2/30/26 | 3000 / 500 | condenser 0.15 |
| Trojan Mining Station | Trojan Swarm | Self-Replicating Machines (121) | 0/8/3 | 2/34/22 | 3500 / 600 | core mine 1.0 |
| Ice Dwarf Station | Scattered-Disc Object | Planet Scouting (130) | 1/11/7 | 2/31/24 | 4000 / 700 | condenser 0.2 |
| Focal Station | Gravitational Focus | Gravitational Lensing (129) | 0/8/13 | 1/26/33 | 4000 / 800 | solar array 0.6 |
| Heliopause Station | Heliopause | Interstellar Precursors (120) | 0/2/5 | 1/26/35 | 4000 / 700 | lighthouse 0.8 |

Merge entries: `zDepend_Horizons_BR_CIV4UnitInfos.xml` gives the 11 builds to `UNIT_SOLARSAIL_WORKER`,
`UNIT_MAGSAIL_WORKER`, `UNIT_NANOWORKER` (only `Type`, `Builds`, `FormationType` restated - batch OT's proven shape;
OT and WI already merge into the same units).

### 14 buildings (ordinary, `RawVicinityBonus` on the resource, technology = the resource's reveal technology)

| building | needs | technology (era, cost col) | iCost | effect |
|---|---|---|---|---|
| Geostationary Power Relay | Geostationary Arc | Orbital Solar Power (Nanotech, 104) | 3805 | +8 production, +20 gold |
| Kordylewski Dust Survey | Lagrange Point | Mass Driver (Nanotech, 101) | 3385 | +15 research, +10 culture |
| Minimoon Ore Works | Minimoon | In-Situ Resources (Nanotech, 101) | 3385 | +10 production, 1 engineer slot |
| Derelict Heritage Survey | Graveyard Orbit | Orbital Debris Remediation (Transhuman, 119) | 6905 | +20 culture, +10 research, +2 happiness |
| Corridor Toll House (review; was Transfer Window Office) | Low-Energy Corridor | Astrogation Constellation (Transhuman, 114) | 5655 | +35 gold, trade-route yield +3 percent |
| Comet Water Works | Extinct Comet | Comet Harvesting (Transhuman, 117) | 6405 | +6 food, +2 health |
| Carbon Feedstock Works | Carbonaceous Asteroid | Asteroid Extraction (Transhuman, 119) | 6905 | +15 production |
| Trojan Waystation | Earth Trojan | Nanomining (Transhuman, 115) | 5905 | +20 research, +10 gold, 1 scientist slot |
| Trojan Claims Survey (review; was Trojan Assay Office) | Trojan Swarm | Self-Replicating Machines (Transhuman, 121) | 7505 | +30 gold, +10 research |
| Centaur Tholin Works (review; was Centaur Ice Depot) | Centaur Planetoid | Kuiper Belt Exploration (Transhuman, 112) | 5255 | +5 food, +5 production, +2 health |
| Comet Rendezvous Works | Jupiter-Family Comet | Fusion Spacecraft (Stellar, 126) | 9105 | +15 production, +10 gold |
| Cryovolatile Works | Scattered-Disc Object | Planet Scouting (Stellar, 130) | 10555 | +20 production, +2 health |
| Focal Relay Exchange | Gravitational Focus | Gravitational Lensing (Stellar, 129) | 10155 | +45 research, +15 espionage |
| Heliopause Watch | Heliopause | Interstellar Precursors (Transhuman, 120) | 7205 | +30 research, +10 culture, +2 happiness |

Categories: the four near-Earth ones `MAPCATEGORY_CISLUNAR` alone, the other ten `MAPCATEGORY_SOLAR_SYSTEM` alone (a
city on its terrain zone is the only kind that can reach the resource). Eras: Nanotech 3, Transhuman 8, Stellar 3.
Food over the batch 11 (cap 10 each). Summed flat output if one city had all 14 (it cannot: the resources lie in
different zones): research 140, gold 115, culture 40, espionage 15, production 73.

## Decisions taken while writing (all inside DECISIONS 11)

* **11 improvements instead of 10.** The parity rule (Q-D) is checked per terrain, and the best live improvement of
  inner space (Mirror Swarm, from cost column 117) is far above that of outer space (Concentrator, from 121) between
  columns 117 and 132. One improvement cannot sit inside both windows, so the stage-1 "Volatile Extraction Rig" for
  four resources became the inner **Asteroid Processing Rig** (Extinct Comet, Carbonaceous Asteroid, Earth Trojan -
  which also removes the stage-1 Trojan station spanning inner and outer space) and the outer **Volatile Extraction
  Rig** (Centaur, Jupiter-Family Comet). For the same reason **Graveyard Orbit stands on cislunar space only** (stage
  1: orbit + cislunar) and **the Low-Energy Corridor on outer space only** (stage 1: inner + outer; outer is also the
  honest home: the network's classic demonstration is comets switching around Jupiter).
* **Parity table** (`verify_br.py` C4, value 10 F + 8 P + 6 C of improvement + resource tile against the best live
  improvement of the terrain, every cost column from the reveal to 137; the live ladders read from the installed XML by
  `_work\live_space.py`): every resource lies between 100 and 125 percent at every column. The rungs sit on the
  techs that raise the live ladders (Artificial Photosynthesis, Orbital Megastructures, Photonic Satellites, Solar
  Ordnance, Planetary Megastructures, Colony Arcology, Molecular Assembly, Star Lifting, Artificial Planets,
  Artificial Stars, Stellar Engine, Kardashev Ascension). The model orders technologies by cost column; two techs of
  the same column researched in another order can open a window of one or two technologies (as in batch OT) - not
  walked through every research order.
* **Overlaps found by the name search** (DECISIONS 5, 12): BZ staged "Geostationary Slot Exchange" (the leasing of arc
  positions) and "Lagrange Port Authority"; BI staged "Comet Tanker Yard". My stage-1 buildings for those resources
  took other angles: Glaser's power relayed to a habitat (Geostationary Power Relay), the Kordylewski dust clouds at
  L4 / L5 (Kordylewski Dust Survey), meeting a returning comet on its timetable (Comet Rendezvous Works). Telescopes
  are BS's: the Focal Relay Exchange is a communications relay, not a telescope; the live "Solar Gravitational Lens
  Telescope" (AO) is untouched.
* **Hotkeys**: the validator knows only the hotkeys live builds use (KB_A C F H I K L M O P Q R S T U W); several
  builds share one, as live builds do.
* **Art defines**: bonus NIFs point at `Art/Terrain/Horizons/hz_bn_<name>/hz_bn_<name>.nif` (TR's convention; models
  requested in `art_BR.tsv`, painted after round 8 closes - the validator warns until they exist). Stand-in if the
  models are not made: point the 14 `NIF` lines at a live space model (e.g. `Art/Terrain/Resources/Tin/copper.nif` as
  Metallic Asteroid does) - never leave a define without a file the game can load. Improvement art reuses live models
  (Starbase, core mine, condenser, lighthouse, solar array), as batch OT did; only buttons are new.

## Glyphs (DECISIONS 11, Q-A) - what the font tool needs

* The 14 resources use `FontButtonIndex` **-100 ... -87** = font symbol row 13, columns 0-13 (bonus character base
  = symbol row 17; row 13 is empty in BOTH live textures, `content\r9\BR_STAGE1.md` 4 and
  `_work\font_free_out.txt`). `glyphs_BR.tsv` lists index, row, column, fallback and the sign; `art_BR.tsv` has one
  `glyph` row per resource.
* **Tool change, after round 8 closes** (`HZ\tools\core_units.py`, not mine to edit): `font_plan` reports every
  index `< 0` other than -364 as a problem and `font_empty_cells` / `fp.cell_box` only address the bonus block
  (`BONUS_ROW0 = 17`, indices 0-249). Needed: (1) accept indices -100 ... -1 for bonuses; (2) map an index to its
  cell as row = 17 + floor(index / 25), column = index mod 25 (Python `//` and `%` already do this for negatives:
  -100 -> row 13 column 0, -87 -> row 13 column 13); (3) test emptiness of those cells in both originals as it does
  for 233-249 (rows 13 and 14 columns 7-24 and 16 columns 8-24 are empty; row 15 and row 16 columns 0-7 hold the 33
  extra symbols - `MAX_NUM_SYMBOLS` - and must never be written); (4) the `remove` path restores them like the
  round-7 cells.
* **Fallback, automatic**: if the game test shows the row-13 glyphs wrong (BR-G2), set `USE_GLYPH_FALLBACK = True` in
  `br_table.py` (all 14 art defines then use 45, the glyph all three live P2K space resources share) and run
  `gen_br.py`. No other file changes.

## Must be seen in the game (round 8's tests own it now; numbering as BR_STAGE1.md 9)

BR-G1 load (no XML error; 14 map bonuses; art defines resolve). BR-G2 glyphs in row 13 at both font sizes.
BR-G3 new Sol maps: copies in the simulated range, none on a body or on Earth. BR-G4 pictures of each resource
alone, with its improvement and on an asteroid-feature plot. BR-G5 an improvement plus a trajectory route connects
the resource; AI / automated workers build ours on resource plots and nowhere else. BR-G6 a building is buildable
only with the resource on an owned radius plot, disabled after `setBonusType(-1)`. BR-G7 the player's save
(`prospectors_BR.md` 5).

## For a later round (DECISIONS 1)

* Round 8's pack workers `UNIT_HZ_SWARM_RIGGER` (DS) and `UNIT_HZ_BELT_PROSPECTOR` (MS) could carry the mining builds
  (Capture Rig, Asteroid Processing Rig, Trojan Mining Station) - not given (Q-G; changing them is a merge on round-8
  units).
* The trickle of new copies could be steered with `iDiscoverRand` on live space improvements (e.g. Asteroid Mine) -
  a merge into live improvements, not this round.
* A route-building AI for space (the Cislunar and Solar Workers) is untested: if the game shows AI cities never
  connect space resources, the trade value of the resources is a human-only matter.

## Doubts

* The resource models share the plot centre with our improvement model and, on about a tenth of open-space plots,
  with an asteroid / ring / Oort feature model floating at z 31-70 (BR_STAGE1.md 5). Only game frames can settle the
  heights.
* Kordylewski clouds: the 2018 measurements support a cloud at L5; their existence is still debated. The pedia says
  "support", not "proved".
* The AI's x5 / /5 valuation of resource plots uses the ACTIVE (human) team's view of the plot
  (`CvPlot::getVisibleBonusState`); AI cities on plots the human cannot see value our improvement at plain parity -
  harmless with the parity rule, untested.

## Sources (every historical claim in the texts)

* Geostationary orbit, Clarke: A. C. Clarke, "Extra-Terrestrial Relays", Wireless World, October 1945. Syncom 3 in
  geostationary orbit 1964 (NASA history). Glaser: P. E. Glaser, "Power from the Sun: Its Future", Science 162,
  22 November 1968.
* Lagrange points: J.-L. Lagrange, "Essai sur le probleme des trois corps", 1772. O'Neill: G. K. O'Neill, "The
  colonization of space", Physics Today, September 1974. L5 Society founded 1975.
* Kordylewski clouds: K. Kordylewski's reports of 1961; J. Sliz-Balogh, A. Barta, G. Horvath, Monthly Notices of the
  Royal Astronomical Society 2018 (parts I and II; imaging polarimetry of L5, 19 August 2017); RAS press release
  "Earth's dust cloud satellites confirmed" (ras.ac.uk) and arXiv 1910.07471 - checked 2026-11-15.
* Minimoons: 2006 RH120 (captured 2006-2007); 2020 CD3 (Catalina Sky Survey, February 2020); 2024 PT5 (ATLAS, found 7
  August 2024; in the Earth-Moon system 29 September - 25 November 2024 without a full orbit; de la Fuente Marcos and
  de la Fuente Marcos, AAS Research Notes 2024; arXiv 2411.08029) - checked 2026-11-15.
* Graveyard orbit: disposal orbit a few hundred kilometres above GEO (ITU-R recommendation S.1003; IADC space debris
  mitigation guidelines). Vanguard 1, launched 17 March 1958, the oldest human-made object still in orbit (NASA).
* Interplanetary Transport Network: W. S. Koon, M. W. Lo, J. E. Marsden, S. D. Ross, "Heteroclinic connections between
  periodic orbits and resonance transitions in celestial mechanics", Chaos 10, 2000 (comet Oterma); S. D. Ross, "The
  Interplanetary Transport Network", American Scientist 94, 2006; Genesis launched 8 August 2001 (NASA/JPL).
* Extinct comets: 3200 Phaethon, discovered 1983 in IRAS data, parent of the Geminids.
* Carbonaceous asteroids: Hayabusa2 sample capsule from Ryugu landed 6 December 2020 (JAXA); OSIRIS-REx capsule from
  Bennu landed in Utah 24 September 2023 (NASA); both samples with hydrated minerals and organics.
* Earth Trojans: 2010 TK7 (WISE, announced July 2011, about 300 m); 2020 XL5 (confirmed 1 February 2022, Santana-Ros
  et al., Nature Communications; about 1 km; a Trojan for at least about 4,000 years; NOIRLab, ESA, IAA-CSIC) -
  checked 2026-11-15.
* Jupiter Trojans: 588 Achilles discovered by Max Wolf, 1906; Lucy launched 16 October 2021, Trojan encounters
  2027-2033 (NASA).
* Centaurs: 2060 Chiron discovered by Charles Kowal, 1 November 1977, cometary coma observed from 1988; rings of 10199
  Chariklo reported 2014 (Braga-Ribas et al., Nature).
* 67P/Churyumov-Gerasimenko discovered 1969; Rosetta arrived August 2014, Philae landed 12 November 2014, mission ended
  30 September 2016 (ESA).
* Eris: discovered on images of October 2003, announced July 2005; IAU definition of planet, August 2006.
* Solar gravitational focus: V. R. Eshleman, "Gravitational lens of the Sun: its potential for observations and
  communications over interstellar distances", Science 205, 1979; C. Maccone, FOCAL mission studies since the 1990s
  ("Deep Space Flight and Communications", Springer 2009).
* Heliopause: Voyager 1 crossed on 25 August 2012 (about 121 AU), Voyager 2 on 5 November 2018 (NASA/JPL);
  Interstellar Probe study by the Johns Hopkins University Applied Physics Laboratory (2019-2021).

## Review (2026-11-15)

Reviewed by r9-rev; changes, fact checks and engine re-derivations in `content\r9\review\REVIEW_BR.md`. Three buildings
re-subjected (overlaps with BE and with the live Comet Cistern), six text facts corrected, `prospectors_BR.md`
sections 3.2, 3.5, 4 and 6 completed.
