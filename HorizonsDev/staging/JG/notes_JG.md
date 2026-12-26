# Batch JG - "the Vault" (round 14 thread: the waste of the atomic age) - notes

Author r14-th7, 2026-12-05/06. Generator `_work\gen_jg.py` (+ `emit_jg.py`, the NX emitter), own checks `_work\verify_jg.py`.
Plan: section JG of `content\r14\CONTENT_PLAN_R14.md`, rows JG of `plan\techs_r14.tsv` / `plan\thread_buildings_r14.tsv`.
All 13 names claimed for JG (`--batch JG`: 0 clashes). Validator `ERRORS: 0  WARNINGS: 0`; `cost_r14.py check`: 0 PRICE /
WEAK; `verify_jg.py`: 0 FAIL. Encyclopedia tone throughout: the texts say what each thing is and what it changed; no
text describes how to handle, process or make radioactive material beyond a general description.

## 1. The list

| # | technology (era, column, cost_col) | items |
|---|---|---|
| 1 | TECH_HZ_VITRIFICATION Vitrification (Atomic, 125, 85) | REG Vitrification Plant, Interim Storage Hall, Hot Cell Laboratory, Cooling Pond Hall |
| 2 | TECH_HZ_DECOMMISSIONING Decommissioning (Atomic, 126, 85) | REG Decommissioning Works, Low-Level Waste Vault; WW Waste Isolation Pilot Plant |
| 3 | TECH_HZ_GEOLOGICAL_DISPOSAL Geological Disposal (Transhuman, 170, 121) | REG Underground Rock Laboratory, Encapsulation Plant; capstone NW Waste Management Agency (BUILDING_HZ_CAPSTONE_VAULT) |
| 4 | TECH_HZ_WASTE_TRANSMUTATION Waste Transmutation (Transhuman, 173, 122) | REG Transmutation Reactor |
| 5 | TECH_HZ_ROLLING_STEWARDSHIP Rolling Stewardship (Stellar, 179, 128) | REG Stewardship Chapter House |
| - | TECH_INDUSTRIAL_ECOLOGY (live, Information, column 131) | WW Onkalo Spent-Fuel Repository (re-homed, decision 12) |

| building | effect | gates | chain |
|---|---|---|---|
| Vitrification Plant | +1 production, +2 health, water pollution -3, air -1 | power | capstone prerequisite |
| Interim Storage Hall | +1 health, preparedness 3, water pollution -2 | nuclear line | replaced by Encapsulation Plant |
| Hot Cell Laboratory | +4 research, Scientist slot, education 2 | power | - |
| Cooling Pond Hall | +1 health, preparedness 4, air pollution -1 | nuclear line | - |
| Decommissioning Works | +3 production, +1 health, water -2, air -1 | nuclear line | - |
| Low-Level Waste Vault | +2 health, water pollution -2 | - | - (WIPP gate) |
| Waste Isolation Pilot Plant (WW) | +4 health, +8 research, +4 culture, +10 percent research, Low-Level Waste Vault / Vitrification Plant +1 research each, Great Engineer 2, preparedness 6, water -6, nuke immune | pop 8, Low-Level Waste Vault | - |
| Onkalo Spent-Fuel Repository (WW) | +5 health, +8 research, +2 culture, Interim Storage Hall / Encapsulation Plant / Cooling Pond Hall +1 research each, Great Engineer 3, preparedness 8, water -8, nuke immune | pop 12, Interim Storage Hall or Encapsulation Plant | - |
| Underground Rock Laboratory | +3 production, +10 research, Scientist + Engineer slot, education 4 | - | capstone prerequisite |
| Encapsulation Plant | +2 production, +3 health, preparedness 5, water -5, air -2 | nuclear line | replaces Interim Storage Hall |
| Waste Management Agency (capstone) | 7 thread buildings (Vitrification Plant, Hot Cell, Cooling Pond, Decommissioning Works, Low-Level Vault, Rock Laboratory, Encapsulation Plant) +2 gold +2 research each; +4 health, +3 happy, +10 research, +4 culture, +15 percent research, Great Engineer 3, preparedness 8, water -6 | 2 Vitrification Plants + 2 Underground Rock Laboratories, bForceNoPrereqScaling | - |
| Transmutation Reactor | bPower, +6 production, +4 gold, +4 research, +3 health, water -6, air -3 | power | - |
| Stewardship Chapter House | +3 happy, +4 research, +10 culture, education 4, preparedness 4 | - | - |

"Nuclear line" = PrereqOrBuildings of the live Nuclear Plant and all of its replacements, a closed set (Nuclear Plant ->
Fast Breeder, Generation IV, D-T Fusion, D-He3 Fusion, He3 Fusion, Antimatter Initiated Fusion, Quantum Vacuum; every
replacement only into others of the set - checked in `Regular_CIV4BuildingInfos.xml` and `Building_Meltdown_...`).

## 2. Decisions

- **Onkalo re-homed (decision 12, which names it).** Trial run 2024, disposal of real fuel expected from 2026: Information
  era, two eras before Geological Disposal (Transhuman). Re-homed to the live TECH_INDUSTRIAL_ECOLOGY (Information, column
  131, enabled, not bGlobal; the Nuclear Plant goes obsolete there and the Generation IV Reactor arrives - a fitting home),
  priced there by `cost_r14.py` (15030). It still belongs to JG. The plan's date "2025" is not used: the text gives the trial
  run of August 2024.
- **The plan's "1.9-billion-year-old bedrock" is not used**: the fetched sources give that age for Sweden's Forsmark site,
  not for Olkiluoto. The text says granite, 430 m (disposal level), 520 m (tunnel bottom).
- **WIPP** (1999) stays on Decommissioning (Atomic, column 126): later than its technology, which decision 12 allows.
- **Chain** Interim Storage Hall -> Encapsulation Plant by `ReplacementBuildings` (no `ObsoleteTech`); the successor holds all
  its predecessor's effects; Onkalo's gate names both. The capstone's gate buildings are never replaced.
- **Plan effects without a tag**: "nuclear plants safer / fewer accidents" became preparedness (HZ_PREPAREDNESS) on the city
  (no tag changes another building's meltdown chance); "repositories cheaper" (Rock Laboratory) became research and
  production (no building-production modifier tag); "-pollution percent" (Transmutation Reactor) became property
  reductions; "+power" is `bPower` as on the live Nuclear Plant; "+stability" is happiness.
- **Capstone strength by DECISIONS_R14 23 / 25** (designed after those rulings): investment counting copies = 15010 + 2 x 1685
  + 2 x 7505 = 33390, bar 1.5 x 5.50 x 33.39 = 275.5, value 295.6 = **1.07**. (`cost_r14.py` still prints CAPSTONE-HIGH from
  the old non-copy bar; decision 25 says to read the "counting copies" ratio.) Its reach is `GlobalBuildingExtraCommerces` on
  its own thread's buildings, the round 11 capstone form; no empire-wide health or happiness.
- **Living persons (decision 19)**: none named. The accelerator-driven design's proposer is not named ("also called the
  energy amplifier").

## 3. Numbers

Atomic cost_col 85: REG 1685, WW 10110, WW target 53.0 - WIPP 55.1 (1.04 x). Industrial Ecology cost_col 94: WW 15030, target
52.5 - Onkalo 73.6 (1.40 x, under the 1.6 cap). Transhuman cost_col 121: REG 7505, NW 15010; cost_col 122 REG 7805; Stellar
cost_col 128 REG 9805. Late REG buildings sized to their era (Transhuman REG health 3-10 live).

## 4. Sources (fetched 2026-12-05/06; Wikipedia via the MediaWiki API plain extract, copies in the author's scratchpad)

| claim | source |
|---|---|
| Vitrification: borosilicate glass in the West, phosphate in the USSR; Sellafield process; glass resists water | en.wikipedia.org "Radioactive waste", "Vitrification" |
| Marcoule: Piver pilot 1969, AVM hot operation June 1978 (first industrial HLW vitrification), over 1000 containers by 1985, method used at La Hague and Sellafield | search results 2026-12-05: osti.gov 22257890 "World first in high level waste vitrification", iaea.org Bulletin 28-1 and 31-4, cea.fr Clefs CEA 14 |
| Strauss "too cheap to meter" 1954, National Association of Science Writers | en.wikipedia.org "Too cheap to meter" |
| Eisenhower Atoms for Peace, UN General Assembly 8 December 1953, quote | en.wikipedia.org "Atoms for Peace" |
| Shippingport: criticality 2 December 1957, shut October 1982 after 25 years, dismantling from September 1985, vessel lifted December 1988 (956 short tons = about 870 t), shipped by water to Hanford, released for unrestricted use, 98 million dollars | en.wikipedia.org "Shippingport Atomic Power Station" |
| Decommissioning 15-30 years or more with safe storage; US 60-year limit | en.wikipedia.org "Nuclear decommissioning" |
| Hot cells: lead glass windows, uses; Argonne remote manipulator contract 1945 | en.wikipedia.org "Hot cell", "Remote manipulator" |
| Spent fuel pools 12 m or more, about 6 m of water suffices, chemistry | en.wikipedia.org "Spent fuel pool" |
| Dry casks: steel cylinders welded or bolted, steel / concrete shielding, air cooled, pads or vaults | en.wikipedia.org "Dry cask storage" |
| Low Level Waste Repository near Drigg, Cumbria, opened 1959, clay trenches, containers from 1988, concrete vaults | en.wikipedia.org "Low Level Waste Repository" |
| WIPP: Carlsbad NM, transuranic waste, licensed 10,000 years, 2,150 ft (660 m), Delaware Basin salt about 250 million years, operation 1999, third after Morsleben and Asse | en.wikipedia.org "Waste Isolation Pilot Plant" (the plan's "655 m" is the same depth in round figures; text says about 660) |
| Asse II research mine from 1965; Morsleben used 1972-1998 | en.wikipedia.org "Deep geological repository" |
| Sandia 1993 marker message (Geological Disposal quote, second-hand); Human Interference Task Force 1981; Sebeok's atomic priesthood | en.wikipedia.org "Long-term nuclear waste warning messages" |
| KBS-3: SKB, cast iron in copper capsules, bentonite, holes 8 m deep, tunnels 500 m down in crystalline rock; also for Onkalo | en.wikipedia.org "KBS-3" |
| Onkalo: Eurajoki / Olkiluoto, 1994 law, site 2000 (ratified 2001), excavation 2004, tunnel 420 / 520 m, copper capsules in bentonite, ~100 years of operation then sealed, 100,000-year canister study | en.wikipedia.org "Onkalo spent nuclear fuel repository" |
| Onkalo disposal depth about 430 m; trial run from August 2024 with empty / test canisters | world-nuclear-news.org "Trial run at Finnish repository starts" and follow-ups (search results 2026-12-05) |
| Aspo Hard Rock Laboratory near Oskarshamn, construction from 1995 | en.wikipedia.org "Aspo Hard Rock Laboratory" |
| Soddy / Rutherford 1901 transmutation, quote (second-hand) | en.wikipedia.org "Nuclear transmutation" |
| Accelerator-driven system, energy amplifier, 1985 precursor | en.wikipedia.org "Accelerator-driven subcritical reactor" |
| MYRRHA: SCK CEN (Mol), lead-bismuth, first phase 100 MeV linac 2026, full 2036 | en.wikipedia.org "MYRRHA" |
| Weinberg 1971 Faustian bargain quote (second-hand) | en.wikipedia.org "Alvin M. Weinberg" |
| Rolling stewardship: custody, knowledge and resources handed to each generation; advocates and critics | search results 2026-12-05 (nuclearhotseat.com Edwards transcript; nuclearfaq.ca Whitlock) - no primary NAS text found |
| Nagra 4 December 1972 by the waste producers and the Confederation; Posiva 1995 by TVO and Fortum; Andra 1979 within the CEA, independent by the law of 30 December 1991; SKB (1970s; year not settled, text gives none) | nagra.ch, swissinfo.ch; en.wikipedia.org "Posiva"; en.wikipedia.org "Agence nationale pour la gestion des dechets radioactifs" and French sources (search results) |

## 5. Doubts / for the coordinator

- Three tech quotes are second-hand (Sandia 1993, Soddy's recollection, Weinberg 1971): decision 20 - the reviewer verifies
  or replaces. Weinberg's paper is given as 1971 per Wikipedia; it was printed in Science in 1972.
- "Rolling stewardship" has no primary source found; the text calls it "the proposal" without a date or author (the plan's
  "proposal of the 1990s" is not used).
- Rolling Stewardship sits in the Stellar era; the chapter house is a cultural building there by design.
