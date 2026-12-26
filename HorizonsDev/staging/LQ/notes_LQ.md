# Batch LQ - "the Quantum" (round 11 thread: physics as a line of thought) - notes

Author `r11-lq`, 2026-11-28. Generator `_work\gen_lq.py` (ONE table; never hand-edit the XML), checker
`_work\verify_lq.py`, fact check `_work\factcheck_LQ.md`. Scout page `content\r11\scout\quantum.md`.

REVIEW 2026-11-28 (r11-rev-t6, on the FINAL plan): `_workeview_LQ.md` supersedes this file where they differ.
In short: all 7 technologies placed (Particle Physics 113 before Solid-State Physics 114, left as the plan has it);
BOTH re-homes WITHDRAWN (Standard Model 12 columns later; Quantum Lab RISKY and later, not earlier); the capstone
trimmed to the rule (15.1 against 14.7) with `bForceNoPrereqScaling`, no coastal requirement; Magdeburg lost its
player-wide Barometer Maker line (1.90 -> 1.39 x the median); the Pauli, Zwicky and Maxwell quotations VERIFIED
(Maxwell's capitals corrected); three unverified details rewritten (Delingha / Lijiang, the 1989 QKD bench test,
"early 1950s").

## 1. The list (written first)

T = 7 `must` technologies. Spares (Impetus Theory, Electrostatics, Quantum Gravity Tests) are not placed: nothing
written for them.

| # | technology (era) | items |
|---|---|---|
| 1 | TECH_HZ_AIR_PRESSURE Air Pressure (Renaissance) | REG Barometer Maker (+gold, +research; Glassware); WW Magdeburg Hemispheres (Regensburg 1654) |
| 2 | TECH_HZ_STATISTICAL_MECHANICS Statistical Mechanics (Industrial) | REG Theoretical Physics Seminar (+research, Scientist slot; University) |
| 3 | TECH_HZ_FIELD_THEORY Field Theory (Industrial) | REG Spark-Gap Laboratory (+research; Electrical Laboratory); WW Cavendish Laboratory (Cambridge 1874); capstone NW Physikalisch-Technische Reichsanstalt (BUILDING_HZ_CAPSTONE_QUANTUM; Berlin 1887) |
| 4 | TECH_HZ_SOLID_STATE_PHYSICS Solid-State Physics (Atomic) | REG Crystal Growth Laboratory (+research, +production; power) |
| 5 | TECH_HZ_PARTICLE_PHYSICS Particle Physics (Atomic) | REG Bubble Chamber Hall (+research, Scientist slot); re-home Standard Model (core WW) |
| 6 | TECH_HZ_QUANTUM_ENTANGLEMENT Quantum Entanglement (Information) | REG Quantum Optics Laboratory (+research, +espionage); WW Micius Satellite (2016); re-home Quantum Lab (core) |
| 7 | TECH_HZ_DARK_MATTER_SEARCHES Dark Matter Searches (Nanotech) | REG Underground Physics Laboratory (hills / peak nearby); WW Gran Sasso Underground Laboratory; space REG Atom Interferometer Baseline; space REG Dark Matter Clock Network |

Planned counts: 9 ordinary (2 space), 4 World Wonders, 1 National Wonder (capstone), 0 units, 2 re-homes.
All names checked with `tools\names_r11.py --mine LQ` (all "free", 2026-11-28).

Final counts (generator run 2026-11-28): 9 ordinary (2 space), 4 World Wonders, 1 National Wonder (capstone), 0 units,
2 re-home proposals, 12 great-people names, 2 hints. Effects and gates: the generator table (one summary line per item).

## 2. Decisions

- **Plan state.** At the last generation `TECH_PLAN_R11.tsv` held ONE LQ row: Air Pressure (x 68, cost_col 55). The
  other six are PROVISIONAL (era medians of live techs: Industrial 67, Atomic 79, Information 92, Nanotech 105).
  `gen_lq.py` reads the plan at every run: re-run it once the plan is complete. No `TECH_PLAN_R11.final`, no
  `weave\plan_by_thread_r11.tsv`. No LQ technology dropped, no spare placed so far.
- **Tradition.** `PROMOTION_HZ_TRADITION_QUANTUM` is staged by NA; the generator found it and wrote the capstone's
  `FreePromoTypes` block.
- **Ownership / names searched.** Live or staged and NOT duplicated: Physics Lab, Laboratory, Research Institute,
  Accelerator, CERN Accelerator (Big Science), Supercollider, Standard Model, Einstein's Laboratory, Isaac Newton's
  College, Bell Labs (so no "Murray Hill Transistor Laboratory"), Royal Institution and Electrical Laboratory (TE),
  Radium Institute, Frontiers of Physics (HL), Plasma Physics Laboratory, Future Circular Collider, Unified Field
  Institute, Dark Matter Detector, Neutrino Observatory, LIGO, Quantum Lab, Experimental Quantum Computer, Quantum
  Internet, Ultracold Atom Laboratory (BL), Far Side Quantum Observatory, Asteroid Neutrino Observatory, Cislunar
  Particle Accelerator; round 11: PF's Copenhagen Institute for Theoretical Physics, Joint European Torus, Obninsk;
  PC's Akademgorodok; PH's Circumlunar Collider and Lunar Crater Radio Telescope (so no far-side radio array here);
  the Frost scout's Kamerlingh Onnes Laboratory, JILA, Institute for Physical Problems, Low-Temperature Laboratory and
  Cold Atom Laboratory (LF, not staged yet - left to them). The scout's "First Solvay Conference" was NOT used: Solvay
  is a living company's name (AGENT_RULES 9); the Physikalisch-Technische Reichsanstalt (a historical body, today's
  PTB) is the capstone instead. The Large Hadron Collider was not made a wonder: Particle Physics carries the live
  Standard Model by re-home and the CERN Accelerator already stands for CERN.
- **Wonders (4 = round(7/2)), one per technology:** Magdeburg Hemispheres (Air Pressure), Cavendish Laboratory (Field
  Theory), Micius Satellite (Quantum Entanglement), Gran Sasso Underground Laboratory (Dark Matter Searches).
  Statistical Mechanics and Solid-State Physics carry none; Particle Physics carries the re-homed Standard Model.
  Continents: Europe x3, Asia (Micius); the Americas appear in the texts (Bell Labs, Homestake, Berkeley) but the
  great American institutions are taken (Bell Labs, Fermilab-type Supercollider, LIGO).
- **Capstone** on Field Theory (the 3rd of 7, Industrial), the PTR founded 1887: needs 2 Barometer Makers + 2 Spark-Gap
  Laboratories (neither obsoletes). If the plan puts Field Theory BEFORE Statistical Mechanics nothing breaks (its
  Seminar bonus simply waits).
- **Units: none.** The scout's only candidate, the Electrical Demonstrator (a travelling lecturer), belongs to
  Electrostatics, a spare that is not placed; as an outcome-mission unit it would also repeat round 4's touring
  troupes, and the AI never uses outcome missions. Physics produced instruments and institutes, not soldiers or
  workers; no honest unit exists for the seven technologies (THREAD_NOTES 8: "take fewer and say so").
- **Research effects with care.** Every percent modifier is LOCAL (CommerceModifiers in the building's own city:
  Micius +10, Clock Network +3); no Global* percent anywhere. Bonuses to other buildings are
  `GlobalBuildingExtraCommerces` on our own thread buildings only (precedent: RZ, CL). Nothing adds food or population.
- **No obsolescence.** No LQ Earth building obsoletes, so the XR retirement rule does not apply.
- **Tech effects.** None (all seven `effects` empty).
- **Re-homes (`rehome_LQ.tsv`, 2 rows).** Standard Model -> Particle Physics (the scout's call) and Quantum Lab ->
  Quantum Entanglement. `rehome_check_r11.py` answers "cannot be answered" for draft-only techs, so each row was
  judged on a live proxy tech at a nearby new-grid column (verdicts in the table). NOT proposed: Supercollider (its
  subject is the superconducting collider; it stays on Superconductors), Dark Matter Detector (Imaginary Physics col
  127 -> Nanotech would be d >= +10 for an ordinary building, outside the acceptance rule).

## 3. Numbers

House rule at cost_col (`content\r8\cost_levels_r8.tsv` rule_REG / rule_NW / rule_WW). Values by
`tools\wonder_rebalance.py value()` (verify_lq.py prints them; provisional prices): Magdeburg 7.74 per 1,000 hammers
(Renaissance median 4.07), Cavendish 9.39 (Industrial 5.63), Micius 5.20 (Information 3.49), Gran Sasso 4.86 (Nanotech
1.64). Capstone: investment = own iCost + 2 Barometer Makers + 2 Spark-Gap Laboratories = 4,030; target 1.5 x 5.63 x
4.03 = 34.0; value 43.3 (1.27 x the target after a trim from 70.7: no percent modifier, +1 per thread
building; DECISIONS 10 says the reviewer trims capstones to the rule exactly once the plan's prices are final). Ordinary Earth buildings sit in the live envelope (Physics Lab +5 research -10 gold, Electrical
Laboratory +4 / -5, Spectral Analysis Laboratory +4, Teaching Laboratory +6, Accelerator +5 / -5, Laboratory +10 / -20;
read with showb.py); ours have no gold upkeep and somewhat smaller research.

## 4. Space buildings and the round-9 caps (ROUND9_GUIDE 5; by hand and by verify_lq.py)

| building | categories | cap it sits under | numbers |
|---|---|---|---|
| Atom Interferometer Baseline | CISLUNAR + SOLAR_SYSTEM | Nanotech ordinary: flat commerce <= 40, slots <= 2, no percent, no food, no per-citizen | +30 research; 1 Scientist slot |
| Dark Matter Clock Network | CISLUNAR + SOLAR_SYSTEM | Nanotech ordinary: flat commerce <= 40; one percent modifier <= 3 | +5 gold +20 research = 25; +3 percent research |

Both: iHurryCostModifier 10000, ratings 1/1/1/1, conquest 66. The Baseline has no building gate (the map categories
keep it to space cities; the only live cold-atom lab, BL's Ultracold Atom Laboratory, comes at Quantum Computing,
possibly later than Dark Matter Searches); the Clock Network needs the Baseline. No named-world category: both are
orbital instruments (the lunar far side is PH's Lunar Crater Radio Telescope and FutureBuildings' Far Side Quantum
Observatory already).

## 5. Sources (every historical claim; second-source check in `_work\factcheck_LQ.md`)

Pages fetched 2026-11-28 (one fetch helper call): Wikipedia "Magdeburg hemispheres", "Cavendish Laboratory",
"Physikalisch-Technische Bundesanstalt", "Laboratori Nazionali del Gran Sasso", "Quantum Experiments at Space Scale"
(Micius), "Big European Bubble Chamber", "Gargamelle", "Zone melting", "Evangelista Torricelli", "BB84"; arXiv
1908.00802 (AEDGE) and 1711.01693 (Zwicky translation, abstract only). Everything else is standard history of physics
from memory and is marked so; the reviewer should treat "memory" lines as single-source.

Technologies
- TECH_HZ_AIR_PRESSURE: Torricelli's tube 1643, amanuensis of Galileo in his last three months (Wikipedia
  "Evangelista Torricelli"); Perier on the Puy de Dome 19 September 1648 for Pascal (draft row; memory); Guericke's
  pump about 1650, Boyle and Hooke 1659, Boyle's law 1662 (draft row; memory). Quote: letter to Ricci, 11 June 1644,
  short English form as Wikipedia quotes it.
- TECH_HZ_STATISTICAL_MECHANICS: Maxwell distribution 1860; Boltzmann 1872-1877, formula on his Vienna gravestone; Gibbs
  1902, coined the name (1884); Planck December 1900; Einstein 1905 (Brownian motion); Perrin 1908 (draft row; memory).
  Quote: Maxwell to Lewis Campbell, 1850, Campbell and Garnett, Life of James Clerk Maxwell (1882) p. 143 (memory;
  VERIFY wording for the reviewer).
- TECH_HZ_FIELD_THEORY: Dynamical Theory read December 1864, printed 1865; Treatise 1873; Hertz at Karlsruhe 1886-1888;
  Marconi 1895-96; Einstein 1905 (draft row; memory). Quote: Phil. Trans. 155 (1865) p. 499, shortened with marks.
- TECH_HZ_SOLID_STATE_PHYSICS: Bloch 1928, Wilson 1931, Seitz 1940, transistor December 1947, Nobel 1956, BCS 1957
  (draft row; memory). Quote: Pauli to Peierls, 29 September 1931, English as in Hoddeson et al., Out of the Crystal
  Maze (1992) (memory; VERIFY wording - if it fails, use an honest epigraph).
- TECH_HZ_PARTICLE_PHYSICS: Gell-Mann and Zweig 1964; SLAC deep inelastic scattering from 1968; Glashow 1961, Weinberg
  1967, Salam 1968; QCD 1973; W and Z at CERN 1983; top quark Fermilab 1995; Higgs announced 4 July 2012 (draft row;
  memory). Quote: Joyce, Finnegans Wake (1939), the source of Gell-Mann's "quark".
- TECH_HZ_QUANTUM_ENTANGLEMENT: EPR 1935, Schrodinger 1935, Bell 1964, Clauser-Freedman 1972, Aspect 1982, loophole-free
  2015 (Delft, Vienna, Boulder), Innsbruck teleportation 1997, Nobel 2022 (draft row; memory). Quote: Schrodinger, Proc.
  Cambridge Phil. Soc. 31 (1935) 555 (memory).
- TECH_HZ_DARK_MATTER_SEARCHES: Zwicky 1933, Coma Cluster (arXiv 1711.01693 abstract: "usually cited as the first
  evidence for dark matter"); Rubin and Ford 1970s; Bullet Cluster 2006; dark matter about five times ordinary matter
  (Planck results); underground xenon / argon / cryogenic detectors (draft row; memory). Quote: Zwicky 1933, trans.
  Andernach 2017 (wording from memory; VERIFY in the paper body).

Buildings
- BUILDING_HZ_BAROMETER_MAKER: Boyle and Hooke's weather records, "barometer" in English in the 1660s (Boyle), makers
  and portable mountain barometers, telegraph weather maps from the 1860s (memory).
- BUILDING_HZ_MAGDEBURG_HEMISPHERES: 8 May 1654 Regensburg, Imperial Diet; about 50 cm; Berlin 1663 before the Elector
  Frederick William; Schott 1657 (Mechanica Hydraulico-Pneumatica); originals in the Deutsches Museum (Wikipedia
  "Magdeburg hemispheres"). Experimenta Nova, Amsterdam 1672 (memory; not on the page). Guericke mayor, pump about
  1650 (draft row).
- BUILDING_HZ_THEORETICAL_PHYSICS_SEMINAR: Kirchhoff to Berlin 1875; Boltzmann's chairs at Graz, Munich, Vienna;
  Sommerfeld's Munich institute 1906 and his students Debye, Pauli, Heisenberg (memory).
- BUILDING_HZ_SPARK_GAP_LABORATORY: Hertz's oscillator and ring receiver, reflection, focusing, pitch prism 1886-1888;
  Branly's coherer (1890); Lodge at Oxford 1894; J. C. Bose in Calcutta mid-1890s (memory).
- BUILDING_HZ_CAVENDISH_LABORATORY: opened 1874, Free School Lane, Maxwell first Cavendish Professor 1871-1879, 30 Nobel
  laureates as of 2019 (Wikipedia "Cavendish Laboratory"); Duke of Devonshire's gift; Rayleigh's electrical units;
  Thomson 1897; Cockcroft and Walton, Chadwick 1932; DNA 1953 (memory).
- BUILDING_HZ_CAPSTONE_QUANTUM: PTR founded 1887 in Charlottenburg, Siemens ceded the land, Helmholtz first president
  (Wikipedia "Physikalisch-Technische Bundesanstalt"); two divisions; Lummer-Pringsheim 1899 and Rubens-Kurlbaum 1900
  cavity measurements behind Planck's law; NPL 1900, NBS 1901 (memory).
- BUILDING_HZ_CRYSTAL_GROWTH_LABORATORY: Czochralski 1916; Teal and Little, germanium 1948; zone refining developed by
  Pfann at Bell Labs (Wikipedia "Zone melting"; "early 1950s" from memory); silicon devices 1950s (memory).
- BUILDING_HZ_BUBBLE_CHAMBER_HALL: Glaser 1952; Alvarez's hydrogen chambers (memory); Gargamelle neutral currents July
  1973 (Wikipedia "Gargamelle"); BEBC 35 cubic metres of liquid, 1973-1984 (Wikipedia "Big European Bubble Chamber").
- BUILDING_HZ_QUANTUM_OPTICS_LABORATORY: laser 1960; Glauber 1963; antibunching 1977; Aspect (memory); BB84 1984
  (Wikipedia "BB84"); first table-top demonstration 1989 over about 32 cm (memory; VERIFY).
- BUILDING_HZ_MICIUS_SATELLITE: QUESS / Micius launched from Jiuquan in August 2016 (15 Aug UTC = 16 Aug Beijing time -
  the text says only "August 2016"); entanglement over about 1,200 km; ground-to-satellite teleportation from Ali
  (Ngari), Tibet; Beijing-Vienna video call (Wikipedia "Quantum Experiments at Space Scale"). Ground stations Delingha
  and Lijiang: Yin et al., Science 356 (2017) 1140 (memory). Mozi and optics (memory).
- BUILDING_HZ_UNDERGROUND_PHYSICS_LABORATORY: Davis at Homestake, 4,850 ft, from the 1960s; Boulby (salt / potash),
  SNOLAB (nickel mine), Modane (Frejus road tunnel, Alps), Gran Sasso (motorway tunnel, Apennines), Canfranc (railway
  tunnel, Pyrenees), Jinping (hydropower tunnel, Sichuan) (memory); Roman lead (Wikipedia Gran Sasso page, CUORE).
- BUILDING_HZ_GRAN_SASSO_UNDERGROUND_LABORATORY: about 1,400 m of rock; three halls about 100 m long; conceived 1979,
  fully operational 1987; largest underground laboratory; CUORE with Roman lead (Wikipedia "Laboratori Nazionali del
  Gran Sasso"); GALLEX, Borexino, XENON (memory).
- BUILDING_HZ_ATOM_INTERFEROMETER_BASELINE: AEDGE, arXiv 1908.00802 (2019): atom interferometers in space for
  ultralight dark matter and mid-band gravitational waves; two satellites (memory); the rest is extrapolation.
- BUILDING_HZ_DARK_MATTER_CLOCK_NETWORK: Derevianko and Pospelov, Nature Physics 10 (2014) 933; Roberts et al. (GPS.DM),
  Nature Communications 8 (2017) 1195, 16 years of GPS clock data (memory); the rest is extrapolation.

Great-people names: dates from standard biographies (memory); all dead; none in `names_existing_r11.tsv` or another
staged batch's `gp_names_*.tsv` (checked).

## 6. For other batches

- Projects (JB): "Bell Test Network" (the scout's idea; key-sharing links between space cities); "Large Hadron
  Collider" (the name is free; a machine fits a project); the 1911 physics council in Brussels only under a name
  that is not a company's.
- Stories (EA-EC): the Puy de Dome ascent of 19 September 1648 after Air Pressure; the scout's quest "The Weight of the
  Air"; Boltzmann's gravestone.
- Civics (ID): an Education civic "Natural Philosophy Chairs" (scout).
- Units: an "Electrical Demonstrator" fits only if the spare Electrostatics is placed.
- LF (Frost): Kamerlingh Onnes Laboratory, JILA and Kapitza's Institute for Physical Problems are left to you.
- Wonder batches: Fermilab, the Stanford linear accelerator, Super-Kamiokande (Japan), SNOLAB (Canada), the Jinping
  underground laboratory (China) and the Raman Research Institute (India) are free subjects.

## 7. Doubts / for the coordinator

- Re-run `gen_lq.py` when the plan is complete (prices are PROVISIONAL for six of seven technologies) and re-run the
  two re-home rows through `rehome_check_r11.py` with the real techs.
- Quotes to verify by the reviewer: Pauli (Solid-State Physics), Zwicky's translation (Dark Matter Searches), Maxwell
  1850 (Statistical Mechanics). If one fails, replace it with an honest epigraph (edit `TECHS[...]` in the generator).
- Units: 0 (section 2). Both space buildings sit on Dark Matter Searches (the latest technology; the Information era
  has only 6 live space buildings, so none on Quantum Entanglement).
- Item names carry no living organisation or person: Micius is a state satellite named after a philosopher; Gran
  Sasso and Cavendish are a mountain and a family. Texts mention living bodies (CERN, Bell Telephone Laboratories, the
  University of Science and Technology of China) and living scientists (Aspect, Clauser, Zeilinger, Derevianko,
  Pospelov) only as public history.
