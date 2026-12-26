# Batch RQ - "the Quest" (round 11 thread: the exploration of extremes) - notes

Author `r11-rq`, 2026-11-28. Generator `_work\gen_rq.py` (ONE table; never hand-edit the XML), checker
`_work\verify_rq.py`, fact check `_work\factcheck_RQ.md`. Scout page `content\r11\scout\quest.md`.

**Review 2026-11-28 (r11-rev-t5): read `_work/review_RQ.md` first - it supersedes the plan state, numbers and doubts below.**

## 1. The list (written first)

T = 6 `must` technologies. Spares (Speleology, Antarctic Science) are not placed: nothing written for them.
cost_col: plan where it has the row, else PROVISIONAL (era median of live techs). Columns below are the provisional
new-grid window from the draft's from / to technologies (`weave\grid_after.tsv`).

| # | technology (era, window on the new grid) | cost_col | items |
|---|---|---|---|
| 1 | TECH_HZ_PRESSURE_PHYSIOLOGY Pressure Physiology (Industrial, after Pneumatic Chemistry 72, before Aviation 99) | 67 prov. | REG Hyperbaric Chamber; REG Altitude Research Station; WW Capanna Regina Margherita |
| 2 | TECH_HZ_POLAR_EXPLORATION Polar Exploration (Industrial, after Food Preservation 80, before International Organizations 88) | 67 prov. | REG Polar Institute; WW Fram; capstone NW International Polar Commission (BUILDING_HZ_CAPSTONE_QUEST) |
| 3 | TECH_HZ_STRATOSPHERIC_BALLOONING Stratospheric Ballooning (Atomic, after Aluminum Smelting 82, before Astronautics 109) | 79 prov. | REG Pressure Gondola Works; unit Stratospheric Balloon (air recon) |
| 4 | TECH_HZ_BATHYSCAPHES Bathyscaphes (Atomic, after Submarine Warfare 99, before Deep Sea Exploration 106) | 79 prov. | REG Deep Submergence Laboratory; WW Bathysphere; unit Research Submersible (sea explorer) |
| 5 | TECH_HZ_ANALOG_MISSIONS Analog Missions (Information, after Astro Environmental Systems 110, before Planetary Colonization 141) | 92 prov. | REG Analog Habitat |
| 6 | ~~TECH_HZ_CREWED_OUTER_PLANET_EXPEDITIONS~~ DROPPED by the final plan (DECISIONS_R11 18) | - | its two Jovian space buildings now sit on Analog Missions + TechTypes TECH_DEEP_SPACE_COLONIES (review) |

Counts: 8 ordinary (2 space, Jovian), 3 World Wonders, 1 National Wonder (capstone), 2 units, 0 re-homes, 11
great-people names, 2 hints. By era: Industrial 6 buildings, Atomic 3 buildings + 2 units, Information 1, Transhuman
2. Effects and gates: the generator table (the run prints one summary line per item).

## 2. Decisions

- **Plan state.** At the last generation (2026-11-28) `TECH_PLAN_R11.tsv` held no RQ row and the marker
  `TECH_PLAN_R11.final` did not exist: all six technologies are PROVISIONAL (era medians: Industrial 67, Atomic 79,
  Information 92, Transhuman 115). `gen_rq.py` reads the plan at every run - RE-RUN it when the plan has the RQ rows
  (prices follow automatically; no text names a neighbouring cell, thread note 3). No technology dropped, no spare
  placed.
- **Tradition.** `PROMOTION_HZ_TRADITION_QUEST` is staged by NA, so the capstone carries its `FreePromoTypes` block.
- **Capstone on technology 2 of 6 (coordinator, please confirm).** The thread has six technologies and begins in the
  Industrial era. The capstone is the International Polar Commission (founded 1879, organised the First International
  Polar Year), which belongs to Polar Exploration, the second technology. Moving it to the middle (Stratospheric
  Ballooning, Atomic) would need an Atomic-era body; the obvious one, the committee of the International Geophysical
  Year, overlaps the live PJ project PROJECT_HZ_GEOPHYSICAL_YEAR, and the other candidates (National Geographic
  Society, the Belgian FNRS, the Explorers Club, Woods Hole) are living organisations. `verify_rq.py` warns instead of
  failing. Its value (45.0) is 1.15 x the 1.5 x investment rule (39.0; trimmed after decision 10's capstone note),
  and its +1 research bonuses reach all six ordinary Earth buildings of the thread, the later ones included.
- **Ownership checked** (`names_r11.py`, staged notes): the poles, Everest and Trieste races are SR's (round 5); McMurdo
  / Little America were offered by PG to RQ or LF - not taken (Fram and the Polar Institute cover the polar side; LF
  may take them); PG has Vostok Station; Biosphere 2 (core building), Mission to Challenger Deep (core), The Callisto
  Expedition (BY), Callisto Resupply Base (core), Radiation Storm Shelter (FB5), the Polar Party (MC, Food
  Preservation), PH's Titan Montgolfiere, UE's Outer-Planet Expedition Ship (prefers our last technology), UR's
  Oceanographic Research Ship / Uncrewed Survey Vessel (surface ships) and Abyssal Submarine (line end) are not
  duplicated. Diving bells, saturation diving and underwater habitats are left to LA (the Fathom).
- **Units (2).** Three earlier threads wrote Industrial recon parties and the live Polar Party already is the polar
  sledge party (Food Preservation, the technology before ours), so RQ takes two units of other ROLES:
  - **Stratospheric Balloon** (Atomic, air recon): deep copy of the live core UNIT_RECON_PLANE. Edits: Type, texts
    (Help added after Civilopedia), PrereqTech, iCost (median unit cost at cost_col 79 = 1150, the Recon Plane's own
    price), UnitUpgrades UNIT_SR71 -> UNIT_DRONE, dropped PrereqAndBuildings (Secret Army Base), BonusType (Petroleum
    Products) and TrainCondition (Aircraft), iAirRange 12 -> 10, iEvasionProbability 40 -> 20, FreePromotions Sentry ->
    Sentry + Sentry II. Keeps PrereqBonuses Aluminum Wares, DOMAIN_AIR, UNITCOMBAT_AIR_RECON and its SubCombatTypes.
    Art: the live hot-air balloon model (ART_DEF_UNIT_BALLOON; NIF + KFM, as the air-domain Airship has), own button.
    Window: the technology lies in Atomic between Aluminum Smelting (82) and Astronautics (109); the target Recon
    Drone is at UAV, new column 123 - at least 14 columns. Gate check (decision 7.4): the Drone also needs a Secret
    Army Base and Unmanned Aircraft, which the balloon does not, so the target is available even later. The edge goes
    OUT of a new unit into a live one; no live unit gains an edge, no merge file, no role-scan case.
  - **Research Submersible** (Atomic, sea explorer): deep copy of the live MC UNIT_HZ_SURVEY_SHIP. Edits: Type, texts,
    PrereqTech, iCost 1150 (UR's Oceanographic Research Ship costs 1200 at a nearby column), Combat STEAM_SHIPS ->
    SUBMARINE, Invisible + SeeInvisible INVISIBLE_SUBMARINE inserted after DefaultUnitAI (the live Submarine's
    order), dropped UnitUpgrades (Coast Guard Cutter) and ObsoleteTech (Coast Guard), BonusType Coal -> Steel Wares,
    dropped PrereqBonuses, iMoves 6 -> 4, iCombat 16 -> 18, iWithdrawalProb 35 -> 60. Art: the live Submarine model at
    fScale 0.4 (0.55 live). No upgrade target: never hidden, no window problem.
- **No re-homes.** Candidates looked at: the Polar Party (Food Preservation, new 80 -> Polar Exploration would shrink
  its 7-column window to Motorcycle at 87 - rejected); Amundsen-Scott South Pole Station (Climate Models: an IGY
  station, Antarctic Science's subject, a spare); Mission to Challenger Deep (Deep Sea Exploration is already the
  right home). `rehome_RQ.tsv` has the header only.
- **No obsolescence.** No RQ Earth building obsoletes (XR retirement rule not triggered).
- **Tech effects.** Only Pressure Physiology has one (`iHealth:1`); 5 of 6 are empty.
- **Tool note.** `validate_r11.py` warns R9-M3 for the Callisto Base Camp's terrain gate (TERRAIN_CALLISTO); the live
  FutureBuildings Callistan Staging Yard and the core Callisto Resupply Base use the same gate, and the base camp is
  a Callisto thing by its nature. Coordinator: accept, or drop the gate (then it is a Jovian building anywhere).

## 3. Numbers

House rule at cost_col (`content\r8\cost_levels_r8.tsv`): REG 770 / WW 4620 / NW 1540 (cost_col 67), REG 1280 /
WW 7680 (79), REG 2305 (92), REG 5905 (115). Values by `tools\wonder_rebalance.py value()` (verify_rq.py prints them):
Capanna Regina Margherita 10.1 per 1,000 hammers (Industrial median 5.63), Fram 8.3 (5.63), Bathysphere 5.5 (Atomic
5.24). Capstone: investment = own iCost + 2 Polar Institutes + 2 Hyperbaric Chambers = 4,620; target 1.5 x 5.63 x
4.62 = 39.0; value 45.0 (first draft 78.3, trimmed). Ordinary Earth buildings sit in the live envelope of their era (RZ's Plate Measuring Bureau
+5 research + slot at Industrial, Solar Tower +7 research at Atomic, Cosmic Ray Observatory +9 at Information; the core
Deep Sea Lab +5 research + slot). The Hyperbaric Chamber is ungated (a Hospital gate would wait for Medicine, new
column 84, possibly after the technology).

## 4. Space buildings and the round-9 caps (ROUND9_GUIDE 5; by hand and by verify_rq.py)

| building | categories | cap it sits under | numbers |
|---|---|---|---|
| Callisto Base Camp | JOVIAN (named world, DECISIONS_R11 10) + vicinity TERRAIN_CALLISTO | Transhuman ordinary: flat commerce <= 60, production <= 15, health + happiness <= 5, slots <= 2, no percent, no food, no per-citizen | +5 gold +30 research = 35; +10 production; +2 health; 1 Scientist slot |
| Telepresence Station | JOVIAN | Transhuman ordinary: flat commerce <= 60; one percent modifier <= 3 | +30 research +5 culture = 35; +3 percent research; 1 Scientist slot |

Both: iHurryCostModifier 10000, ratings 1/1/1/1, conquest 66. MAPCATEGORY_JOVIAN covers the giant planets, their moons
and the Kuiper-belt terrain (memory of the FutureBuildings work); never a colony core. Round-9 peers: Isolation Studies
Laboratory (+45 research, +2 happiness), FB5 Callistan Staging Yard (+20 production +25 gold, trade route).

## 5. Sources (every historical claim; second-source check in `_work\factcheck_RQ.md`)

Pages fetched 2026-11-28 through the Wikipedia / Wikiquote API (plain-text extracts, kept in the session scratchpad
`rq\web`). "Memory" marks a general fact not fetched.

Technologies
- TECH_HZ_PRESSURE_PHYSIOLOGY: Zenith 15 April 1875, above 8,000 m (recorders 8,600 m), Sivel and Croce-Spinelli died,
  Tissandier survived (Wikipedia "Zenith (balloon)"); Eads Bridge 15 deaths, Brooklyn Bridge, "the bends"
  (Wikipedia "Decompression sickness"; "History of decompression research and development": Andrew Smith 1873);
  Bert 1878, La Pression barometrique, oxygen toxicity (Wikipedia "Paul Bert"), nitrogen bubbles 1878 (History of
  decompression research); Haldane 1908 tables with Boycott and Damant (Wikipedia "John Scott Haldane"). Quote: honest
  epigraph = the book's title (no verified Bert or Haldane quotation exists on Wikiquote).
- TECH_HZ_POLAR_EXPLORATION: Franklin 1845, Erebus and Terror, searches from 1848 (Wikipedia "Franklin's lost
  expedition"); Fram drift 1893-1896 (Wikipedia "Fram"); Amundsen 14 December 1911 (memory; also NA's tradition text),
  Scott's party died on the return 1912 (Wikipedia "Scott Polar Research Institute"); First IPY 1882-83, eleven
  nations, 12 Arctic + 2 sub-Antarctic stations (Wikipedia "International Polar Year"). Quote: Cherry-Garrard, The
  Worst Journey in the World (1922), Introduction p. xvii (Wikiquote).
- TECH_HZ_STRATOSPHERIC_BALLOONING: Piccard and Kipfer 27 May 1931, Augsburg, 15,781 m, pressurized aluminium gondola,
  hydrogen (Wikipedia "Auguste Piccard"); Explorer II 11 November 1935, Stratobowl, 22,066 m, Stevens and Anderson; a
  fatal Russian stratospheric attempt 1934 (Wikipedia "Explorer II"); Manhigh 1957-58 (Wikipedia "Project Manhigh");
  Excelsior III 16 August 1960, 31,333 m, free fall 4 min 36 s, main canopy at 5,334 m (Wikipedia "Project
  Excelsior"). Quote: the plaque "This is the highest step in the world" (same page; Stratocat 2010).
- TECH_HZ_BATHYSCAPHES: Bathysphere 1930-1934, 923 m on 15 August 1934 (Wikipedia "Bathysphere"); Trieste: Piccard's
  design, petrol float, iron-shot ballast, bought by the US Navy 1958, Challenger Deep 23 January 1960 with Jacques
  Piccard and Don Walsh, about 10,916 m (Wikipedia "Trieste (bathyscaphe)"); Alvin commissioned 5 June 1964, 1977
  Galapagos vents (about 20 C), chemosynthesis (Wikipedia "DSV Alvin"). Quote: Beebe, Half Mile Down (1951 ed.), p. 148
  (Wikiquote).
- TECH_HZ_ANALOG_MISSIONS: Biosphere 2 closure 1991-1993, crew of eight, Oracle, Arizona (Wikipedia "Biosphere 2"); MDRS
  built in the early 2000s near Hanksville, Utah (Wikipedia "Mars Desert Research Station"); Concordia first winter-over
  February 2005, French-Italian, hosts ESA scientists (Wikipedia "Concordia Station"); Mars-500 520 days, 3 June 2010 to
  4 November 2011, six men, Moscow (Wikipedia "Mars-500"); HI-SEAS Mauna Loa, from 2013, NASA-funded to 2018 (Wikipedia
  "HI-SEAS"). Quote: Byrd, Alone (1938), ch. 2 (Wikiquote).
- TECH_HZ_CREWED_OUTER_PLANET_EXPEDITIONS: HOPE study 2003, Callisto chosen, surface base making propellant, remote
  exploration of Europa, waystation with a Jupiter gravity assist, crewed mission "possible in the 2040s" (Wikipedia
  "Callisto (moon)", section Potential crewed exploration); radiation at Callisto about 0.01 rem per day, flux about 300
  times lower than at Europa (same page). Quote: Nansen, "A New Route to the North Pole", The Forum 11 (1891),
  pp. 693-709 (Wikiquote); quoted from "man wants to know" to the end of that passage.

Buildings
- BUILDING_HZ_HYPERBARIC_CHAMBER: Moir, Hudson River tunnel, first medical airlock 1889-90 after about 25 percent of the
  workforce were dying, quickly applied throughout the industry (Wikipedia "Ernest William Moir"; History of
  decompression research). Uses of hyperbaric oxygen (carbon monoxide, gas gangrene, problem wounds): memory (standard
  indications of hyperbaric medicine).
- BUILDING_HZ_ALTITUDE_RESEARCH_STATION: Pic du Midi observatory begun 1878 at 2,877 m (Wikipedia "Pic du Midi de
  Bigorre"); Jungfrau railway to the Jungfraujoch 1912 (Wikipedia "Jungfraujoch"); Sphinx observatory laboratories,
  1949 cosmic-ray plates and the charged K-meson (Wikipedia "Sphinx Observatory"); Haldane's Pikes Peak expedition 1911
  (Wikipedia "John Scott Haldane").
- BUILDING_HZ_CAPANNA_REGINA_MARGHERITA: 4,554 m on Punta Gnifetti (Signalkuppe), Italian Alpine Club, prefabricated
  and carried up by mules and men, opened 18 August 1893 in the presence of Queen Margherita, research station for
  high-altitude medicine under Angelo Mosso, Istituto Mosso 1907 at about 2,900 m, meteorological station 1899, new hut
  opened 1980 (Wikipedia "Capanna Regina Margherita").
- BUILDING_HZ_POLAR_INSTITUTE: SPRI founded 1920 by Frank Debenham as the national memorial to Scott and his companions
  (Wikipedia "Scott Polar Research Institute"); Debenham a geologist of the Terra Nova expedition (Wikipedia "Frank
  Debenham"); AARI founded 3 March 1920 as the Northern Research and Trade Expedition, later crewed drifting stations
  North Pole (Wikipedia "Arctic and Antarctic Research Institute").
- BUILDING_HZ_FRAM: Jeannette wreckage and the drift theory (Wikipedia "Fridtjof Nansen", "Fram"); Colin Archer of
  Larvik, greenheart sheathing, wide and shallow, launched 26 October 1892; farthest north of the ship 85 57 N, Nansen
  and Johansen 86 14 N; Sverdrup 1898-1902; Amundsen 1910-1912; installed in the Fram Museum in 1935 (Wikipedia "Fram").
- BUILDING_HZ_CAPSTONE_QUEST: Weyprecht's address at Graz, 18 September 1875, to the 48th meeting of German scientists
  and physicians: fixed stations, identical instruments, fixed intervals (Wikipedia "Karl Weyprecht"); International
  Polar Commission founded 1879 by Neumayer and Weyprecht (Wikipedia "Georg von Neumayer"); Weyprecht died 1881;
  eleven nations, 12 + 2 stations; later Polar Years 1932-33, IGY 1957-58, 2007-09 (Wikipedia "International Polar
  Year").
- BUILDING_HZ_PRESSURE_GONDOLA_WORKS: Piccard's pressurized aluminium gondola (Wikipedia "Auguste Piccard"); Explorer II
  gondola of a magnesium-aluminium alloy, welded into a sphere (Wikipedia "Explorer II"); Bathysphere's soda lime for
  the crew's breath (Wikipedia "Bathysphere"); capsule equipment of the 1950s (Wikipedia "Project Manhigh"; memory).
- BUILDING_HZ_DEEP_SUBMERGENCE_LABORATORY: Alvin, syntactic foam, mother ship (Wikipedia "DSV Alvin"); Nautile (France),
  Mir (USSR, built in Finland), Shinkai 6500 (Japan, 1990), Jiaolong (China, 7,062 m in 2012) (Wikipedia
  "Deep-submergence vehicle", "Shinkai 6500", "Jiaolong (submersible)").
- BUILDING_HZ_BATHYSPHERE: Barton's design, three fused-quartz windows, 1.45 m, telephone in a rubber hose, Nonsuch
  Island, Gloria Hollister taking notes, 923 m on 15 August 1934, record until 1949 (Barton's Benthoscope), displayed at
  the New York Aquarium on Coney Island since 2005 (Wikipedia "Bathysphere").
- BUILDING_HZ_ANALOG_HABITAT: FMARS completed summer 2000, Devon Island, Haughton crater (Wikipedia "Flashline Mars
  Arctic Research Station"); MDRS the second Mars Society station (Wikipedia "Mars Desert Research Station"); communication
  delay up to 25 minutes in Mars-500 (Wikipedia "Mars-500"); weekly outings in simulated spacesuits (Wikipedia "HI-SEAS").
- BUILDING_HZ_CALLISTO_BASE_CAMP: HOPE 2003, low radiation, propellant production (Wikipedia "Callisto (moon)"); the
  modules banked with ice are an extrapolation.
- BUILDING_HZ_TELEPRESENCE_STATION: HOPE's remote exploration of Europa from Callisto (same); light time Earth-Jupiter
  at least about 33 minutes (memory: 588 million km at the closest).

Units
- UNIT_HZ_STRATOSPHERIC_BALLOON: Genetrix 10 January - 6 February 1956, 512 launched from Gardermoen, Evanton,
  Oberpfaffenhofen, Giebelstadt and Incirlik, 54 recovered, protests, U-2 successors, film reused for Luna 3 (Wikipedia
  "Project Genetrix"); sounding balloons since the 1890s and post-war polyethylene balloons above 20 km: memory.
- UNIT_HZ_RESEARCH_SUBMERSIBLE: Alvin 1964, Palomares bomb located March 1966, 1977 vents, Titanic dives July 1986
  (Wikipedia "DSV Alvin"); 6,000-7,000 m craft of France, the USSR, Japan and China (Wikipedia "Deep-submergence
  vehicle", "Shinkai 6500", "Jiaolong (submersible)").

Great-people names: dates from Wikipedia biographies (Bert, Mosso, Haldane, Weyprecht, Neumayer, Nansen, Piccard pages
fetched; Archer, Barton, Beebe, Jean Piccard from memory); all dead; none clashes (`names_r11.py --batch RQ`).

## 6. For other batches

- Projects (JB): Antarctic Treaty (1 December 1959, PG's idea too); Excelsior Jump (1960); Trieste Descent is SR's race.
- Stories (EA-EC): "the Zenith disaster" (1875, Paul Bert's letter that arrived too late); "the bolt that shot across the
  deck" (Bathysphere leak test, 1932); "Genetrix film on the far side of the Moon".
- Promotions (NB): Oxygen Apparatus (high-altitude moves for explorers), Cold-Weather Gear.
- Civics (ID): a Purpose civic "Spirit of Adventure" (scout's idea).
- Frost (LF): McMurdo Station or Little America, the Antarctic Treaty, ice-core laboratories - not taken by RQ.
- Fathom (LA): diving bells, saturation diving, Conshelf / Sealab / Tektite / Aquarius - not taken by RQ.

## 7. Doubts / for the coordinator

- Capstone on technology 2 of 6 (section 2) - confirm or name another subject.
- Re-run `gen_rq.py` when the plan has the RQ rows (all six prices are provisional).
- R9-M3 warning for the Callisto terrain gate (section 2, tool note).
- The Telepresence Station has no gate: any Jovian city may build it (a Callisto-only variant would need the base camp).
- The Research Submersible has no upgrade target on purpose; if UR's Uncrewed Survey Vessel should become its
  successor, that is one edit (window from Bathyscaphes to Unmanned Naval Vehicles must be >= 8 columns).

## 8. Review (2026-11-28)

- The two technology quotations of Pressure Physiology (the title page of Paul Bert's book, 1878) and Stratospheric
  Ballooning (the plaque on the Excelsior III gondola, 1960) are HONEST EPIGRAPHS from primary documents (coordinator:
  acceptable, marked as epigraphs in `techs_RQ.tsv`).
- Reviewer's checks: `content/r11/research/factfetch/fetch_026/029/030_a3c18d79cd.md`; pages fetched by the reviewer
  (en.wikipedia raw: Margherita Hut, Callisto (moon) HOPE section, Sphinx Observatory, Project Excelsior, Georg von
  Neumayer, Karl Weyprecht; en.wikiquote William Beebe). Details in `_work/review_RQ.md`.
