# Batch NL - "the Second Life of Things" (round 14, thread author r14-th9, 2026-12-05)

Generator `_work\gen_nl.py` (+ `emit_nl.py`, form of `HZ\staging\RK`), own checks `_work\verify_nl.py`, art `_work\art_NL.tsv`,
technology texts `techs_NL.tsv` + GameText. Checks at hand-back: validator `ERRORS: 0  WARNINGS: 0`; `cost_r14.py check`
0 PRICE / WEAK; `names_r14.py --batch NL` 0 clashes (all 13 Types claimed for NL); `verify_nl.py` 0 problems.

## 1. The list

| Type | name | kind | technology (column) | gates | effect | chain |
|---|---|---|---|---|---|---|
| BUILDING_HZ_SCRAP_SORTING_HALL | Scrap Sorting Hall | REG 1685 | Urban Mining (126) | Recycling Center or Junkyard | +3 prod, +2 gold | replaced by Materials Recovery Works |
| BUILDING_HZ_ELECTRONICS_DISMANTLING_WORKS | Electronics Dismantling Works | REG 1685 | Urban Mining | Electronic Waste Recycling Depot | +2 prod, +4 gold | - |
| BUILDING_HZ_COMMUNITY_REPAIR_CLINIC | Community Repair Clinic | REG 1685 | Urban Mining | - | +1 happy, +2 culture, education 3 | - |
| BUILDING_HZ_REMANUFACTURING_PLANT | Remanufacturing Plant | REG 1685 | Urban Mining | power, Factory | +2 prod, +5 percent prod | - |
| BUILDING_HZ_DEMOLITION_AUDIT_OFFICE | Demolition Audit Office | REG 1685 | Urban Mining | - | +2 prod, +2 gold | replaced by Material Passport Registry |
| BUILDING_HZ_TOKYO_URBAN_MINE_MEDALS | Tokyo Urban Mine Medals | WW 10110 | Urban Mining | pop 8, Electronics Dismantling Works | +5 prod, +6 gold, +10 culture, +3 happy, EDW +2 gold / Scrap Sorting Hall +1 gold everywhere, GE 2, tourism 5 | value 57.1 / target 53.0 (1.08 x) |
| BUILDING_HZ_FRESHKILLS_PARK | Freshkills Park | WW 15030 | **Industrial Ecology** (live 131, Information) | pop 10, Landfill | +15 culture, +4 happy, +3 health, tourism 8, air / water pollution -20 | value 71.2 / target 52.5 (1.36 x) |
| BUILDING_HZ_MATERIALS_RECOVERY_WORKS | Materials Recovery Works | REG 7805 | Material Passports (171) | Scrap Sorting Hall, Recycling Center or Junkyard | +6 prod, +10 percent prod, air pollution -15 | replaces Scrap Sorting Hall |
| BUILDING_HZ_MATERIAL_PASSPORT_REGISTRY | Material Passport Registry | REG 7805 | Material Passports | Demolition Audit Office | +15 gold, +10 research, -10 percent maintenance | replaces Demolition Audit Office |
| BUILDING_HZ_COMPONENT_BANK | Component Bank | REG 7805 | Material Passports | - | +12 prod, +8 gold | - |
| BUILDING_HZ_CAPSTONE_SECOND_LIFE_OF_THINGS | Secondary Materials Exchange | NW 15610 (capstone) | Material Passports | 2 EDW + 2 Remanufacturing Plants, bForceNoPrereqScaling | +17 gold, +5 research, +10 percent gold, +1 trade route, GE 3; EDW / Reman +2 gold, MRW / Component Bank +3 gold, Registry +2 research everywhere | value 128.9 / rule 128.8 (exact) |
| BUILDING_HZ_LANDFILL_MINE | Landfill Mine | REG 7805 | Landfill Mining (172) | Landfill or Bacterium Landfill | +10 prod, +10 gold, +2 health, water pollution -20 | - |
| BUILDING_HZ_BIOLEACHING_HEAP | Bioleaching Heap | REG 7805 | Landfill Mining | - | +10 prod, +6 gold, water pollution -10 | - |

Technologies (texts only; rows are the plan's): TECH_HZ_URBAN_MINING, TECH_HZ_MATERIAL_PASSPORTS, TECH_HZ_LANDFILL_MINING
(advisor ECONOMY each, no effect tag).

## 2. Decisions and changes against the plan (for the coordinator)

1. **Freshkills Park re-homed** (DECISIONS_R14 12, named there): the landfill closed 2001, park works 2008-2037 = Information era,
   two eras before Landfill Mining (Transhuman). Home `TECH_INDUSTRIAL_ECOLOGY` (live column 131 -> 138 after the weave, Information,
   not bGlobal, enabled; industrial ecology = material and waste flows), priced there (cost_col 94: 15,030). Still counted as the
   thread's wonder. The plan's date "2036" is the planned completion (2035-2037).
2. **Repair Cafe -> Community Repair Clinic** (`BUILDING_HZ_COMMUNITY_REPAIR_CLINIC`): "Repair Cafe" is the name of a living
   foundation's movement (Repair Cafe Foundation, 2010); rule 7 forbids it as an item name. Text tells the 2009 story without names.
3. Tokyo Urban Mine Medals (2017-2019) sits on Urban Mining (Atomic): a wonder LATER than its tech is allowed; kept.
4. Chains are inside the thread by `ReplacementBuildings` (Scrap Sorting Hall -> Materials Recovery Works, Demolition Audit Office ->
   Material Passport Registry); the successors list the predecessor in `PrereqOrBuildings` (construction gate), MRW also the live
   Recycling Center / Junkyard so cities without the hall can build it. No `ObsoleteTech`: nothing retires into a core building.
   The capstone needs only buildings that are never replaced (EDW, Remanufacturing Plant).
5. Live gate buildings checked in the installed XML (`showb`): Recycling Center, Junkyard, Electronic Waste Recycling Depot,
   Factory, Landfill, Bacterium Landfill carry no `ReplacementBuildings` and are not named in any other building's replacement
   list - a gate on them cannot be locked out.
6. Empire-wide effects are `GlobalBuildingExtraCommerces` on the thread's own buildings only; live precedent of the same form and
   era: round 11's Solar Furnace of Odeillo (RK, Atomic, every Ceramic Insulator Works +2 research). No food, no population.
7. No great-person names and no hints: round 14 has no units / Python; the brief's "Write" list does not ask for them.

## 3. Sources (fetched 2026-12-05; W = en.wikipedia.org raw page)

- Urban mining: W "Urban mining" (Nanjyo, Tohoku University, 1980s; recycled gold ~20 percent of 2,700 t in 1997; NIMS 2010 estimate
  6,800 t gold in Japan's used electronics; Agbogbloshie). W "Electronic waste recycling" (Switzerland first system 1991, refrigerators).
- Lavoisier quote: Project Gutenberg eBook 30775, Elements of Chemistry, trans. Robert Kerr, text line "We may lay it down as an
  incontestible axiom, that, in all the operations of art and nature, nothing is created; an equal quantity of matter exists both
  before and after the experiment..." (quoted from "in all the operations").
- Tokyo medals: tokyoupdates.metro.tokyo.lg.jp/en/post-277/ (about 5,000 medals all recycled; over 6 million phones; 78,985 tonnes;
  Rio 2016 about 30 percent; children learning about urban mines); paralympic.org/news/tokyo-2020-collects-metals-medals (collection
  from 2 April 2017, 2,400 shops and 350 local government offices, 8 t raw metal -> about 2 t pure); W "2020 Summer Olympics" (announced
  February 2017; bronze complete November 2018, rest by March 2019; designs unveiled 24 July 2019). The designer (living) is not named.
- Freshkills: W "Freshkills Park" (2,200 acres; construction from October 2008; partial opening 2012; full 2035-2037; three times
  Central Park; 2006 draft master plan; grasshopper sparrows from 2015); W "Fresh Kills Landfill" (1948 opening, largest in world by
  1955, 29,000 short tons a day in 1986, 150 million short tons, mounds up to about 225 ft, 1996 law, last barge 22 March 2001, WTC
  rubble). Landfill gas is NOT claimed (no fetched source).
- Material passports: W "Material passport" (2012 Utrecht thesis; BAMB; EU DPP under Regulation (EU) 2024/1781); bamb2020.eu/about-bamb
  (started September 2015, 3.5 years, Horizon 2020, 15 partners from 7 countries, 6 pilots); cordis.europa.eu/project/id/642384
  (1 September 2015 - 28 February 2019). Quote: EUR-Lex CELEX 32008L0098, Article 4(1), verbatim (list markers dropped).
- Landfill mining: W "Landfill mining" (Hiriya / Tel Aviv 1953; trommels, magnets, air classifiers, odour sprayers; aluminium above
  bauxite; US 30-year monitoring; refill after reclamation); circulareconomy.europa.eu Machiels "Closing the Circle" page (Remo
  landfill, Belgium, over 18 million tonnes, area restored to nature, half a million landfills in the EU-27). Dickens quote: Project
  Gutenberg eBook 883, Book I ch. 2.
- Buildings: W "Repair Cafe" (18 October 2009 Amsterdam-West theatre; over 1,000 in March 2016; over 3,818 in October 2025);
  W "Remanufacturing" (Lund 1984 definition; product list; recoating of engine parts; locomotive rebuilds; warranty comparable to new;
  US growth 15 percent 2009-2011; 2 percent of US manufacturing 2020); W "Deconstruction (building)" (548 million tons C and D waste
  2015, 90 percent from demolition; Buffalo non-profit 2006); W "Materials recovery facility" (over 300 in the US); W "Biomining"
  (Temple and Colmer 1951; industrial biomining 1960s; Canadian uranium 1970s; mine waste the largest use, e-waste gold the most
  studied); W "Kalundborg Eco-industrial Park" (first exchange 1972 gas to the plasterboard plant; 1997: 30,000 t coal saved, 200,000 t
  fly ash and clinker avoided).

## 4. Doubts

- The value model counts `GlobalBuildingExtraCommerces` at 10 cities: the capstone's numbers are exact to the rule, not tuned to a
  160-city empire.
- `PrereqOrFeature` / features are not used in NL. Freshkills' gate `BUILDING_LANDFILL` is common (Sanitation); intended.
