# Batch TE - "the Engine" (power and energy), round 7 "Tapestry"

Everything (names, numbers, texts, art briefs, re-homes, great-person names, hints) is in ONE table in
`_work\gen_te.py`; run it to rewrite all generated files; `_work\verify_te.py` checks the batch's own rules.
Validate with an ABSOLUTE path (see "Tool note").

## What the batch holds (quota of THREADS_R7: 9 buildings, 4 World Wonders, 1 National Wonder, 0 units - met)

| tech (cost_col) | ordinary | wonder |
|---|---|---|
| Atmospheric Engine (58) | Engine House 535 | Dudley Castle Engine (WW) 3210 |
| Voltaic Pile (63) | Electroplating Works 655 | Royal Institution (WW) 3930 |
| Electromagnetism (64) | Dynamo Works 680, Electrical Laboratory 680 | - |
| Alternating Current (68) | Substation 800 | Adams Power Plant (WW) 4800; Institution of Electrical Engineers (NW, capstone) 1600 |
| Lithium-Ion Batteries (87) | Battery Cell Plant 1845, Battery Recycling Plant 1845 | - |
| Grid Storage (92) | Battery Storage Farm 2305 | Dinorwig Power Station (WW) 13830 |
| Orbital Solar Power (104) | Powersat Assembly Yard (orbital: CISLUNAR + SOLAR_SYSTEM) 4755, hurry 10000 | - |

Earth costs = mod table at the plan's cost_col (validator-checked). The one space building follows the Orbitals
house style (Nanotech 4,555-5,955, ending 55, the four cost modifiers 1, iHurryCostModifier 10000, iConquestProb 66).

## Design decisions

* Technologies carry NO direct effect: none of the whitelist tags is the plain meaning of a power technology
  (no worker speed, trade or health line fits a steam pump or a battery). Advisors / flavours copied from the
  neighbours (Steam Power, Electricity, Hydroelectricity, Renewable Energy, Plastic Electronics).
* No ObsoleteTech anywhere: the Engine House (mine drainage), Substation, Dynamo Works and Electrical Laboratory are
  modest and stay useful; the capstone therefore always has non-obsolete prerequisites.
* Real inputs/outputs: Engine House needs Coal (+1 production per coal / iron / copper / tin / lead ore);
  Electroplating Works takes Copper Wares + Silver Ingots and provides Silver Wares; Dynamo Works needs Iron Wares +
  copper (wares or ingots); Battery Cell Plant needs Lithium and provides Electrolytic Cells (a second, sensible source
  beside the live Factory (Electrolyte Cells), which oddly needs Omega Fatty Acid); Battery Recycling Plant needs
  Electrolytic Cells and provides Lithium; Battery Storage Farm needs Electrolytic Cells, Power Lines and a solar PV,
  solar mirror or wind plant. All TechCityTrade techs are no later than the building's tech (checked: Coal 48,
  Silver Ingots 25, Copper Wares 24, Iron Wares 33, Lithium 57, Electrolytic Cells 87).
* Envelope: ordinary buildings sit beside Cement Mill / Parts Maker / Steam Crane / Physics Lab (cols 57-66: +3
  production, +2 gold, +10-20 percent, one specialist) and Smart Grid / EV station (col 87: +4 production, +3 gold).
  Wonders mirror Edison's Workshop, Isaac Newton's College, Hoover Dam (Horizons HI), Three Gorges Dam.
* Engine checks read in the DLL: PowerYieldModifiers applies to every yield incl. commerce
  (`CvCity.cpp` 4733, 11037-11040) - Substation's {0,5,0} (review R7: was {0,10,5}); FreeAreaBuilding gives the building to the OWNER's cities in
  the wonder's area (`CvPlayer.cpp` 7493-7497) - Adams Power Plant; TechYieldChanges is in hundredths (live Mining Camp
  200 = +2) - Dynamo Works +2 production with Electricity.
* Capstone (Institution of Electrical Engineers, NW, Alternating Current = 4th of 7): needs 2 Dynamo Works,
  1 Electrical Laboratory, 2 Substations (map-scaled, none obsoletes); +5 research, 2 Engineers; GlobalBuildingExtra-
  Commerces: Dynamo Works +1 gold, Electrical Laboratory +1 research, Substation +1 gold +1 research, Battery Storage
  Farm +1 gold (review R7: the 2s became 1).
* Round-7 review, applied 2026-11-14 (coordinator's decisions): Dynamo Works +10 -> +5 percent production;
  Substation powered bonus {0,10,5} -> {0,5,0}; the Adams Power Plant keeps its free Substations on the continent
  (its strategy text now says five percent production).
* Royal Institution sits on Voltaic Pile (Davy's batteries, 1807) rather than Electromagnetism (Faraday 1831): both are
  told in its text. Pearl Street and an Edison wonder were not made (Edison's Workshop exists).
* Orbital Solar Power gets the orbital Powersat Assembly Yard (+10 production, Phased-Array Power Transmitter built 50
  percent faster in that city); its Earth side is the re-homed OP line (below). It names the live OP building
  BUILDING_HZ_PHASED_ARRAY_TRANSMITTER (allowed: live Horizons) and the P2K / core solar arrays as PrereqOrBuildings,
  copied from that transmitter.

## Re-homes (rehome_TE.tsv) - verdicts of tools\rehome_check.py

| Type | old -> new | verdict |
|---|---|---|
| BUILDING_HZ_PHASED_ARRAY_TRANSMITTER | Wireless Electricity (105) -> Orbital Solar Power (104) | SAFE-EARLIER |
| BUILDING_HZ_RECTENNA_FARM | same | SAFE-EARLIER |
| BUILDING_HZ_LUNAR_NIGHT_RECTENNA | same | SAFE-EARLIER |
| BUILDING_HZ_DUST_STORM_RECTENNA | same | SAFE-EARLIER |
| BUILDING_SOLAR_POWER_SATELLITE | Microwave Weaponry (93) -> OSP (104) | RISKY alone (strands Microwave Power Plant); propose only as a PAIR with the next row |
| BUILDING_MICROWAVE_POWER_PLANT | Microwave Weaponry (93) -> OSP (104) | SAFE-LATER |
| BUILDING_SMART_GRID | Fuel Cells (87) -> Grid Storage (92.5) | SAFE-LATER; borderline subject, coordinator decides |

**Coordinator's decision (2026-11-14):** ACCEPTED the four power-beaming rows (transmitter, Rectenna Farm, Lunar
Night Rectenna, Dust-Storm Rectenna -> Orbital Solar Power). NOT accepted: Solar Power Satellite + Microwave Power
Plant (an 11-column delay is too disruptive) and Smart Grid (borderline subject). Those three rows are removed from
`rehome_TE.tsv` (and from gen_te.py's table); the table above keeps them only as the record of what was proposed.

For the coordinator (as proposed):
* BONUS_HZ_BEAMED_POWER (OP's file) keeps TechCityTrade TECH_WIRELESS_ELECTRICITY: after the OP re-home the
  transmitter and rectennas exist one column before their bonus works. Changing the bonus's TechReveal/TechCityTrade to
  TECH_HZ_ORBITAL_SOLAR_POWER would close the gap (not done: not my batch).
* Titan Relay Rectenna (Abyss Colonization) and Beamed Power Mains (Electromagnetic Voltage) deliberately not moved.
* SPS + Microwave Power Plant moving 11 columns LATER is a real delay of a live power plant (16 production); and the
  P2K Solar Satellite Array (Lunar Manufacturing, col 102) gives SPS as a FreeBuilding - two columns before OSP.
  Whether a FreeBuilding is granted before its tech is UNVERIFIED. If in doubt, drop these two rows.
* Rejected: Steam Crane -> Atmospheric Engine (SAFE-EARLIER, but a steam crane is not an atmospheric engine);
  Power Lines -> Alternating Current (RISKY, strands 10 power plants, and power lines are not AC as such).

## Sources (fetched 2026-11-14; the session's web-search budget ran out early, so facts were checked by fetching
## the pages directly)

* Atmospheric engine, Dudley Castle engine: https://en.wikipedia.org/wiki/Newcomen_atmospheric_engine (1712 Conygree
  Coalworks Tipton; Newcomen ironmonger of Dartmouth, partner Calley; Papin 1690; ~12 strokes/min; over a hundred
  engines by Newcomen's death; Watt 1769; Barney engraving 1719; replica 1986 Black Country Living Museum).
  Savery patent wording: https://en.wikipedia.org/wiki/Thomas_Savery
* Voltaic pile: https://en.wikipedia.org/wiki/Voltaic_pile (Galvani 1780s, letter 20 March 1800, materials,
  Nicholson and Carlisle 1800, Davy 1807). Davy quotation: https://en.wikiquote.org/wiki/Humphry_Davy (Bakerian
  Lecture 1807, Phil. Trans. 1808 pt. 1 pp. 4-5) - a fragment of his sentence, capitalised; wording exact.
* Electromagnetism: https://en.wikipedia.org/wiki/Hans_Christian_%C3%98rsted (1820),
  https://en.wikipedia.org/wiki/Dynamo (Faraday disk 1831, Pixii 1832, Wilde / Siemens / Wheatstone / Varley
  1866-67, Gramme 1871, Woolrich 1844), https://en.wikipedia.org/wiki/Transformer (Henry 1832 independently).
  Faraday quotation: https://en.wikiquote.org/wiki/Michael_Faraday (journal 10,040, 19 March 1849; Bence Jones,
  Life and Letters of Faraday 1870, II p. 248).
* Alternating current: https://en.wikipedia.org/wiki/War_of_the_currents (DC ~110 V, ~1 mile; Great Barrington March
  1886; Tesla licence July 1888; 176 km three-phase 1891 at the Frankfurt exhibition; Niagara 1893),
  https://en.wikipedia.org/wiki/William_Stanley_Jr. (20 March 1886), https://en.wikipedia.org/wiki/Transformer (Gaulard
  and Gibbs 1882, ZBD patents 1885). Tesla quotation: https://en.wikisource.org/wiki/My_Inventions chapter III.
* Lithium-ion: https://en.wikipedia.org/wiki/Lithium-ion_battery (Exxon titanium disulfide 1970s, Goodenough and
  Mizushima 1980, Yoshino / Asahi Kasei 1985, Sony 1991, price -99 percent 1991-2024, Nobel 2019 and its citation
  "for the development of lithium-ion batteries"). The living laureates are not named except Yoshino (a public Nobel
  laureate, named as the maker of the carbon anode); Whittingham is "a chemist at Exxon".
* Grid storage: https://en.wikipedia.org/wiki/Grid_energy_storage (pumped hydro 181 GW 2023, batteries ~1 GW 2013 ->
  ~88 GW 2023, Alpine pumped storage end of 19th century). Edison quotation: https://en.wikiquote.org/wiki/Thomas_Edison
  (Elbert Hubbard, The Fra, vol. 5 no. 1, April 1910, pp. 6-7) - a REPORTED remark; flagged as such in the quote line
  ("as reported in 1910"). If the fact-checker prefers a primary text, replace it.
* Orbital solar power: https://en.wikipedia.org/wiki/Space-based_solar_power (Glaser 1968, patent 1973, Brown 1964,
  NASA/DOE from 1978 with 1 km antenna / 10 km rectenna / 2.45 GHz, O'Neill lunar material, JAXA 2015 1.8 kW / 50 m,
  Caltech MAPLE 2023). Quotation: https://patents.google.com/patent/US3781647A/en (first sentence of the abstract;
  granted 25 December 1973).
* Royal Institution: https://en.wikipedia.org/wiki/Royal_Institution (1799, Rumford, 21 Albemarle Street, Davy's
  elements, Christmas Lectures and Friday Discourses 1825, ten elements, fifteen Nobel laureates).
* Adams Power Plant: https://en.wikipedia.org/wiki/Adams_Power_Plant_Transformer_House (25 August 1895, Forbes 1893,
  ten 5,000 hp Westinghouse generators on Tesla / Lamme designs, 20,000 V to Buffalo, Lockport, Tonawanda, closed
  1961, McKim Mead and White, NHL 1983).
* Dinorwig: https://en.wikipedia.org/wiki/Dinorwig_Power_Station (Elidir Fawr, 1974-1984, 425 million pounds, six
  300 MW units, 1,728 MW max, ~16 s, Marchlyn Mawr ~636 m / Llyn Peris ~100 m, hall 180 x 51 m).
* Institution of Electrical Engineers: https://en.wikipedia.org/wiki/Institution_of_Electrical_Engineers (1871 STE,
  1880, 1888, Kelvin 1889, Savoy Place 1909, Charter 1921, BS 7671, IET 2006).
* Electroplating: https://en.wikipedia.org/wiki/Electroplating (Brugnatelli 1805, ~30 years unused, Elkingtons 1840 with
  Wright's cyanide, Woolrich generator 1844).
* Electrical Laboratory: https://en.wikipedia.org/wiki/Cavendish_Laboratory (1874, Duke of Devonshire, Maxwell).
* Battery Storage Farm: https://en.wikipedia.org/wiki/Hornsdale_Power_Reserve (1 December 2017, 100 MW / 129 MWh,
  Loy Yang A3 trip 14 December 2017, battery 8 s ahead of Gladstone).

## Unsure / UNVERIFIED

* Building texts written from general knowledge, not checked against a page: Engine House (Cornish engine houses as
  the emblem of a mining landscape; Watt engines in later houses), Dynamo Works (motor = dynamo run the other way;
  first buyers electroplaters and arc lighting - the electroplating use IS sourced), Substation (late 1880s-1890s),
  Battery Cell Plant (process steps, dry rooms), Battery Recycling Plant (black mass, hydro- / pyrometallurgy, EU
  recycled-content rules), Powersat Assembly Yard (extrapolation; no claim that it was built).
* Great-person notes not checked against a page: Plante 1859, Henry as first Secretary of the Smithsonian, Gramme
  Belgian, Ampere's unit, Savery's phrase; the names themselves are certain (and absent from the game).
* Davy quotation is a fragment of a longer sentence (capitalised first word).
* Not tested in the game: the free Substation of the Adams Power Plant in cities that lack Power Lines (FreeAreaBuilding
  bypasses the build prerequisites; the Substation's bonus still needs power).

## Tool note

`python tools\hz_validate.py staging\TE` (relative path) reports this batch's gp_names and hints as duplicates "of
batch TE" (14 false ERRORs: the self-skip compares a relative with an absolute path). With the absolute path:
ERRORS 0, WARNINGS 1 (the RISKY Solar Power Satellite re-home, intended).
