# Batch NH - "the Air Harvest" (round 14 thread: food from air, gas and current) - notes

Author `r14-th8`, 2026-12-05. Generator `_work\gen_nh.py` (THE table) + `_work\emit_r14t.py` (writer and own checks,
identical copy in NF NH NK). Outputs: `Modules\Horizons\Horizons_NH_CIV4BuildingInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_NH_CIV4GameText.xml`, `techs_NH.tsv`, `_work\art_NH.tsv` (4 tech icons, 13
building icons, 3 splashes). Sources under `_work\src`.

Checks (2026-12-05): own checks 0 failures; `cost_r14.py check` 0 PRICE / WEAK; `validate_r14.py` ERRORS 0 WARNINGS 0;
`names_r14.py --batch NH` 0 clashes.

## 1. The list

| # | technology (era, column, cost_col) | items |
|---|---|---|
| 1 | TECH_HZ_SINGLE_CELL_PROTEIN (Atomic, 124, 85) | REG Single-Cell Protein Plant, Mycoprotein Works, Yeast Feed Factory, Culture Collection; WW Billingham Protein Plant |
| 2 | TECH_HZ_GAS_FERMENTATION (Transhuman, 170, 121) | REG Gas-Fermentation Plant, Hydrogen Bacteria Farm, Flue Gas Feed Plant; capstone NW Institute of Microbial Food |
| - | TECH_ECOLOGICAL_ENGINEERING (live, Information, live 125, cost_col 90) | WW MELiSSA Pilot Plant (re-homed, decision 12) |
| 3 | TECH_HZ_MICROBIAL_ELECTROSYNTHESIS (Transhuman, 171, 122) | REG Electrosynthesis Cell Hall |
| 4 | TECH_HZ_ELECTRO_AGRICULTURE (Stellar, 179, 128) | REG Acetate Plant, Dark Farm |

| Type | name | kind | iCost | effect | gates / chain |
|---|---|---|---|---|---|
| BUILDING_HZ_SINGLE_CELL_PROTEIN_PLANT | Single-Cell Protein Plant | REG | 1685 | +3 food, +1 prod, air pollution 2 | power; Oil or Natural Gas (PrereqBonuses); replaced by Gas-Fermentation Plant |
| BUILDING_HZ_MYCOPROTEIN_WORKS | Mycoprotein Works | REG | 1685 | +2 food, +2 gold, +1 health | power |
| BUILDING_HZ_YEAST_FEED_FACTORY | Yeast Feed Factory | REG | 1685 | +2 food, +1 prod, +1 gold, water pollution 1 | - |
| BUILDING_HZ_CULTURE_COLLECTION | Culture Collection | REG | 1685 | +3 research, 1 Scientist, education 3 | - |
| BUILDING_HZ_BILLINGHAM_PROTEIN_PLANT | Billingham Protein Plant | WW | 10110 | +4 food, +10 prod, +8 gold, +6 research, +3 culture, +1 health, SCP Plant +2 gold, Yeast Feed +1 gold, GE 2, air pollution 3 | power, pop 10, PrereqOrBuildings SCP Plant / Gas-Fermentation Plant |
| BUILDING_HZ_GAS_FERMENTATION_PLANT | Gas-Fermentation Plant | REG | 7505 | +8 food, +2 prod | power (upgrades from SCP Plant) |
| BUILDING_HZ_HYDROGEN_BACTERIA_FARM | Hydrogen Bacteria Farm | REG | 7505 | +6 food, +1 health | power; replaced by Dark Farm |
| BUILDING_HZ_FLUE_GAS_FEED_PLANT | Flue Gas Feed Plant | REG | 7505 | +5 food, +2 gold, air pollution -10 | power |
| BUILDING_HZ_CAPSTONE_AIR_HARVEST | Institute of Microbial Food | NW (capstone) | 15010 | Mycoprotein / GF Plant / H-Bacteria / Flue Gas +2 gold each, Culture Collection +3 research; +15 gold, +25 research, GS 3, education 10 | 2 Mycoprotein Works + 2 Culture Collections, bForceNoPrereqScaling 1 |
| BUILDING_HZ_MELISSA_PILOT_PLANT | MELiSSA Pilot Plant | WW | 12630 | +12 research, +5 pct research, +3 health, Culture Collection +1 research, GS 2, education 6 | pop 12, Culture Collection in city |
| BUILDING_HZ_ELECTROSYNTHESIS_CELL_HALL | Electrosynthesis Cell Hall | REG | 7805 | +6 food, +4 prod | power |
| BUILDING_HZ_ACETATE_PLANT | Acetate Plant | REG | 9805 | +4 food, +3 prod, +4 gold | power |
| BUILDING_HZ_DARK_FARM | Dark Farm | REG | 9805 | +10 food, +2 health | power (upgrades from Hydrogen Bacteria Farm) |

## 2. Decisions

- **Rename (for the coordinator):** the plan's "Pruteen Plant" (BUILDING_HZ_PRUTEEN_PLANT) is the brand name of ICI's
  product (the Science Museum sample bears "the Pruteen brand"); AGENT_RULES 7 forbids brands as item names. The wonder
  is now **Billingham Protein Plant** (BUILDING_HZ_BILLINGHAM_PROTEIN_PLANT; claimed, the old claim released). The pedia
  still names Pruteen as history. `plan\wonders_taken_by_threads.tsv` line 46 still says "Pruteen Plant" - the
  coordinator may update it. `gen_nh.py RENAMED` maps the plan row to the new Type for the own checks.
- **Re-home (decision 12):** MELiSSA Pilot Plant (inaugurated June 2009 = Information era) on Gas Fermentation
  (Transhuman) would be two eras late. Homed on TECH_ECOLOGICAL_ENGINEERING (live Information, live column 125 -> 132
  after the weave, cost_col 90, enabled, not bGlobal; the validator agrees): closed artificial ecosystems are its subject.
  Priced there (WW 12630). Its gate is a Culture Collection (an Atomic thread building) in the city.
- **Chains:** SCP Plant -> Gas-Fermentation Plant and Hydrogen Bacteria Farm -> Dark Farm by `ReplacementBuildings`
  (no ObsoleteTech, as in NF). The one building that requires a chain member (Billingham) lists the whole chain in
  `PrereqOrBuildings`. Capstone prerequisites (Mycoprotein Works, Culture Collection) are never replaced.
- **Food:** the thread is about food; flat food on Earth buildings only (+2..+3 Atomic; +5..+10 Transhuman / Stellar,
  in line with installed River Restoration Authority +8 / Orbital Produce Market +10 at similar prices). No food percent,
  no per-citizen food, no population, no food in any space building. My reading of the brief's "no food gifts" = no
  free population / food grants; if the coordinator reads it as "no food yields", the food lines are one field each in
  the table. Wonders carry at most +4 food.
- **No space buildings** in this thread: round 9's rule (no food off Earth) would strip every one of them of its point.
  The Dark Farm's "+food % in space cities" became flat food on Earth ("under ice": round 13's Ice Age fits).
- **Plan effects changed:** Electrosynthesis Cell Hall "+food %" became flat food (no percent food anywhere); Yeast Feed
  Factory "+food for herds" is flat food.
- **Strength:** Billingham 54.6 vs 53.0 (1.03 x), MELiSSA 49.2 vs 44.1 (1.12 x), capstone 125.7 vs 123.8 (1.02 x) -
  all local effects; no empire-wide line.
- No living private person named as proposer except as the author line of a cited paper (Nevin and colleagues; Hann
  and colleagues). Companies named only as history (ICI dissolved 2008; BP's Lavera work 1963 named only as "oil
  companies" / "the Lavera refinery").

## 3. Sources (fetched 2026-12-05; files in `_work\src`)

- SCP history: food yeast a quarter million tons by mid-1960s; Soviet 900,000 t by 1970; BP / Champagnat, Lavera pilot
  plant March 1963, Grangemouth authorised; Champagnat UNESCO Science Prize 1976; Soviet BVK plants, eight by 1989 under the
  Ministry of Microbiological Industry, closed over alkane toxicity; term coined 1966 by Carroll L. Wilson of MIT:
  Wikipedia "Single-cell protein" (`src\Single_cell_protein_wiki`).
- Pruteen: Science Museum Group "Pruteen sample" (co8452715): first SCP animal feed, Methylophilus methylotrophus on
  methanol, 1970s, discontinued late 1980s, ICI then worked with Rank Hovis McDougall on Fusarium venenatum
  (`src\sciencemuseum_pruteen_html`); Wikipedia "Billingham Manufacturing Plant": first low-pressure methanol plant 1966,
  Pruteen late 1970s, production unit on Belasis Avenue, rising gas / methanol prices and cheaper competing feeds, pig
  trial paper (Braude 1977) (`src\Billingham_Manufacturing_Plant_wiki`). The plan's "1,500 cubic metres, 50,000 tonnes a
  year, largest fermenter" could not be confirmed on a fetched page (Nature 1980 and Papers Past refused the fetch) - not
  used.
- Mycoprotein: Rank financed research mid-1960s (excess wheat), 3,000 fungi, Fusarium venenatum 1968, heat treatment for
  RNA, launched 1985: Wikipedia "Mycoprotein"; found near the Thames at Marlow: "Billingham Manufacturing Plant"; sold in
  Europe and North America: "Single-cell protein".
- Torula grown on wood liquor from paper making: Wikipedia "Torula".
- ATCC founded 1925, national centre for deposit and distribution, 150+ countries: Wikipedia "ATCC (company)".
- Hydrogen bacteria: isolated in the first half of the 20th century, Hydrogenomonas, C. necator formerly H. eutrophus
  "well nourished and robust": Wikipedia "Cupriavidus necator". Safety testing of hydrogen-oxidising bacterial protein
  (Xanthobacter sp. SoF1) as food: Choi et al., Genes and Environment 2026, Europe PMC 41782075.
- MELiSSA: ESA, begun 1989, consortium of 30 organisations (2023): Wikipedia "MELiSSA"; pilot plant inaugurated (June
  2009) in Barcelona, five compartments, 40 rats equal one person's oxygen, veterinary supervision, quote "an artificial
  ecosystem to recover food, water and oxygen from waste (faeces and urine), carbon dioxide and minerals": esa.int "Life
  support pilot plant paves the way to Moon and beyond" (`src\esa_melissa_pilot_html`); compartments 1-5 and their
  functions, School of Engineering, UAB: webs.uab.cat MELiSSA Pilot Plant (`src\uab_mpp_html`). The day (4 June 2009) is
  from web search results only, so the texts say "June 2009".
- Microbial electrosynthesis: Nevin et al., mBio 2010, PMID 20714445 (Sporomusa ovata, graphite cathode, acetate, over 85
  percent of electrons): Europe PMC; Wikipedia "Microbial electrosynthesis" (renewable power; feeding plants).
- Electro-agriculture: Hann et al., Nature Food 2022, PMID 37118051 (two-step CO2 electrolyser, acetate, yeast,
  mushroom-producing fungus, green alga in the dark, nine crop plants, about fourfold solar-to-food efficiency); Crandall,
  Harland-Dunaway, Jinkerson, Jiao, Joule 2024, doi 10.1016/j.joule.2024.09.011 - WashU "How to grow food without light"
  (`src\washu_electroag_html`: plants modified to feed on acetate and photosynthesis, goal of plants fully on acetate,
  land freed, lettuce and tomatoes first).
- Malthus quote: Wikiquote "Thomas Robert Malthus" (`src\wq_Malthus.wiki`). The Churchill "whole chicken" quote was
  rejected: already the quote of TECH_HZ_CELLULAR_AGRICULTURE (batch TH).

## 4. Doubts / for the coordinator

- The rename above (brand rule) and the line in `wonders_taken_by_threads.tsv`.
- Food reading of the brief (section 2).
- Flue Gas Feed Plant, Acetate Plant, Dark Farm, Hydrogen Bacteria Farm are sober extrapolations (described as such in
  their texts); their operational details (washing of flue gas, stacked racks) are generic, not from a fetched page.
