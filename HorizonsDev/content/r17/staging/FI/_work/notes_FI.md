# Batch FI (round 17 "Mosaic", Industrial, columns 81-99) - notes of r17-a5

Generator: `_work\gen_fi.py` (ONE table; writer `_work\emit_r17.py`). Checks: `_work\verify_fi.py`, `_work\parts_r17.py`
(value parts dump, read only). Neighbour dump: `_work\neigh_FI.txt` (`neigh_r17.py`). Sources (page texts): `_work\src\`.

24 plan rows, need 29, staged 29: ordinary 21, NW 2, WW 6 (wonders 8 of 29 = 28 percent). Production in 14 of 21
ordinary. No item obsoletes (no ObsoleteTech): all live on to the end, so 4.7's 12-column rule holds trivially.
No religion / civic / corporation / bonus gate. Gates used: coastal (bWater) x3, iMinAreaSize 10 (Great Eastern),
hills or peaks nearby (Ben Nevis). No GlobalBuildingExtraCommerces (R17-EVERY), no empire-wide effect.

## The list (plan tech (col) | Type | name | kind | gates | effect | real anchor)  v/k = value per 1,000 iCost

1. INDUSTRIAL_LIFESTYLE (81) | HZ_SAVINGS_BANK | Savings Bank | ORD | - | +3 gold, +10 pct gold, +1 happy | Ruthwell Parish Savings Bank 1810 (Henry Duncan) | v/k 15.07
2. DEPUTIZATION (82) | HZ_MOUNTED_POLICE_POST | Mounted Police Post | ORD | - | crime -2, +3 XP mounted and law units, -2 gold | North-West Mounted Police 1873-74 | 19.79
3. MILITARY_SCIENCE (82) | HZ_SCHOOL_OF_MUSKETRY | School of Musketry | ORD | - | +4 XP and +20 pct prod gun units, +1 prod, instructor slot, education 5 | Hythe 1853 | 11.98
4. EMANCIPATION (83) | HZ_FREEDMENS_SCHOOL | Freedmen's School | ORD | - | +1 research, +1 culture, +1 happy, education 5 | Freedmen's Bureau schools 1865-72 | 13.34
5. STEAMPUNK (83) | HZ_STEAM_HAMMER_FORGE | Steam Hammer Forge | ORD | - | +4 prod, +10 pct prod, +10 pct sea units, air poll 2 | Nasmyth / Bourdon 1839-42 | 13.89
6. STEAMPUNK (83) | HZ_GREAT_EASTERN | Great Eastern | WW | coastal, area 10 | +2 trade routes, gold 6, research 3, +25 pct sea units, GE 2, tourism 6 | SS Great Eastern 1858 (cable 1866) | 9.96
7. THERMODYNAMICS (83) | HZ_STEAM_USERS_ASSOCIATION | Steam Users' Association | NW | - | +3 prod +10 pct, research 3, 2 engineers, GE 2, flammability -20 once | Manchester 1855 | 18.32
8. BALLOON_WARFARE (84) | HZ_BALLOON_FACTORY | Balloon Factory | ORD | - | +3 prod, +2 research, +4 XP / +15 pct prod air | Army Balloon Factory Farnborough 1905; Union Balloon Corps 1861 | 12.11
9. HZ_STEAM_DREDGING (84) | HZ_HARBOUR_TRUST | Harbour Trust | ORD | coastal | +1 trade route, +10 pct route yield, +2 gold, +1 prod | Mersey Docks and Harbour Board 1857 | 10.32
10. FIREFIGHTING (85) | HZ_SALVAGE_CORPS_STATION | Salvage Corps Station | ORD | - | +2 gold, +1 happy, flammability -30 once | Liverpool 1842, London 1865-66 | 16.09
11. HZ_VULCANIZATION (85) | HZ_TYRE_WORKS | Tyre Works | ORD | - | +3 prod +10 pct, +15 pct wheeled, +1 gold, air poll 1 | Thomson 1845, Dunlop 1888 | 12.89
12. REFINING (85) | HZ_LUBRICATING_OIL_WORKS | Lubricating Oil Works | ORD | - | +2 prod +10 pct, +3 gold, water poll 1, flam 4 | James Young, Bathgate 1851 | 11.42
13. REFINING (85) | HZ_BOBRKA_OIL_MINE | Bobrka Oil Mine | WW | - | +6 prod, gold 8, +2 happy, GE 2, tourism 5 | Bobrka 1854, Lukasiewicz (Historic Monument of Poland) | 9.93
14. COMBUSTION (86) | HZ_GAS_ENGINE_WORKS | Gas Engine Works | ORD | - | +4 prod +10 pct, +1 gold, +1 research, air poll 2 | Otto and Langen, Cologne 1864 / Deutz 1869 / 1876 | 13.81
15. COMBUSTION (86) | HZ_BERTHA_BENZ_DRIVE | Bertha Benz's Drive | WW | - | +1 route, +15 pct route yield, gold 5, culture 4, +2 happy, GE 3, tourism 8 | 5 Aug 1888 Mannheim-Pforzheim | 10.98
16. MARXISM (86) | HZ_WORKERS_EDUCATIONAL_SOCIETY | Workers' Educational Society | ORD | - | +2 research, +1 culture, +1 happy, education 5 | German Workers' Educational Association, London (Schapper) | 13.16
17. MARXISM (86) | HZ_DAS_KAPITAL | Das Kapital | WW | - | research 11 +10 pct, culture 4, Great Statesman 4, education 12 | Capital vol. I 1867 | 8.61
18. METEOROLOGY (86) | HZ_BEN_NEVIS_OBSERVATORY | Ben Nevis Observatory | WW | hills/peak | research 12 +10 pct, 2 scientists, GS 3, education 8, tourism 2 | summit observatory 1883-1904 | 9.13
19. POLYMERIZATION (86) | HZ_PHENOLIC_RESIN_WORKS | Phenolic Resin Works | ORD | - | +3 prod +5 pct (+5 pct with power), +2 gold, air poll 2, flam 3 | Bakelite 1907-09 | 10.29
20. POLYMERIZATION (86) | HZ_LINOLEUM_WORKS | Linoleum Works | ORD | - | +2 prod +5 pct, +2 gold, +1 health, flam 3 | Walton 1860/63, Staines 1864 | 11.77
21. BARBED_WIRE (87) | HZ_WIRE_MILL | Wire Mill | ORD | - | +3 prod +10 pct, +1 food, +1 gold, air poll 2 | Glidden 1874; Washburn and Moen | 11.84
22. WOMENS_SUFFRAGE (88) | HZ_WOMENS_COLLEGE | Women's College | ORD | - | +3 research, +1 culture, +1 happy, education 6 | Girton 1869 | 14.08
23. ANIMATION (91) | HZ_GERTIE_THE_DINOSAUR | Gertie the Dinosaur | WW | - | culture 10, gold 3, +3 happy, Great Artist 3, tourism 10 | McCay 1914 (National Film Registry) | 9.73
24. EXPRESSIONISM (91) | HZ_WOODCUT_STUDIO | Woodcut Studio | ORD | - | +4 culture, +1 gold, artist slot, GA 1, tourism 2 | Die Bruecke 1905-13 | 19.05
25. HZ_SYNTHETIC_GEMS (94) | HZ_JEWEL_BEARING_WORKS | Jewel Bearing Works | ORD | - | +2 prod +10 pct, +3 gold | jewel bearings 1704, Verneuil 1902 | 10.98
26. HZ_MARGINALISM (96) | HZ_BRITISH_ECONOMIC_ASSOCIATION | British Economic Association | NW | - | gold 4, research 8, +10 pct both, 2 merchants, GM 2, education 6 | 1890, Royal Economic Society 1902 | 16.86
27. HZ_FISHERIES_SCIENCE (97) | HZ_RESEARCH_TRAWLER_BASE | Research Trawler Base | ORD | coastal | +3 food, +1 prod, +3 research, +1 gold, education 2 | Hjort, Michael Sars, Bergen 1900 | 10.47
28. HZ_STATISTICAL_MECHANICS (98) | HZ_PHYSICAL_CHEMISTRY_LABORATORY | Physical Chemistry Laboratory | ORD | - | +3 research +5 pct, +5 pct prod, GS 1, education 3 | Ostwald, Leipzig 1887 | 13.63
29. HZ_TITLE_REGISTRATION (99) | HZ_LAND_MORTGAGE_BANK | Land Mortgage Bank | ORD | - | +6 gold +10 pct, +1 food, +1 prod | Credit Foncier 1852; Torrens 1858 | 10.83

Targets (core_baseline, IND): ordinary 9.95-20.37, NW 15.90-26.19, WW 8.15-13.04. Value tool: 29 scored, 0 flagged.
Cost check: 0 PRICE / WEAK lines. Names: 0 clashes. Validator: ERRORS 0 WARNINGS 0. verify_fi: faults 0.

## Live neighbours (value tool / audit building_values.tsv, v/k)
Industrial Lifestyle: WW Tomioka Silk Mill. Deputization: Sheriff's Office 132.09 (police post stays far below it;
no copy - frontier mounted post vs town office). Military Science: WW Arc de Triomphe 7.78. Emancipation: NW
Emancipation Proclamation. Thermodynamics: Cement Mill 12.06. Balloon Warfare: Balloon Rides 18.53 (leisure; ours is
the army factory). Steam Dredging: WW Manchester Ship Canal 5.96. Firefighting: NW National Fire Service (ours is the
insurers' salvage corps, not a fire brigade). Vulcanization: Rubber Goods Works 10.24 (ours makes tyres). Meteorology:
Meteorology Lab 35.74 (ours is a mountain-summit WW). Barbed Wire: Barbwire Fence 54.18 (fence vs the mill). Women's
Suffrage: Day Care Center 60.57. Animation: Animation Studio 35.06. Expressionism: WW Chilehaus 7.09. Synthetic Gems:
Synthetic Ruby Works 14.48 (ours turns its rubies into bearings). Marginalism: Faculty of Economics 10.94. Fisheries
Science: Landings Statistics Office 7.43. Statistical Mechanics: Theoretical Physics Seminar 10.30. Title Registration:
Land Registry 9.63 (ours lends against the register). Other era WWs: Meiji Jingu 9.12, Creative Constructions 10.64.
Each ordinary stands beside these neighbours; none replaces or is replaced by another building (no PrereqOrBuildings).

## Sources (all fetched to `_work\src`, en.wikipedia.org)
Savings_bank; Henry_Duncan_(minister); North-West_Mounted_Police; Small_Arms_School_Corps (School of Musketry);
Freedmen's_Bureau; Steam_hammer; SS_Great_Eastern; Boiler_explosion; Manchester_Steam_Users'_Association;
Royal_Aircraft_Establishment; Union_Army_Balloon_Corps; Mersey_Docks_and_Harbour_Company (Board); Dredging;
Port_of_Liverpool; London_Salvage_Corps; Tire; James_Young_(chemist); Ignacy_Lukasiewicz; Bobrka (Krosno County);
Kerosene_lamp; Nicolaus_Otto; Otto_engine; Bertha_Benz; Bertha_Benz_Memorial_Route; Karl_Schapper; Communist_League;
Das_Kapital; Ben_Nevis; Bakelite; Leo_Baekeland; Phenol_formaldehyde_resin; Linoleum; Barbed_wire;
Girton_College,_Cambridge; Gertie_the_Dinosaur; Die_Bruecke; Jewel_bearing; Royal_Economic_Society; Johan_Hjort;
Wilhelm_Ostwald; Torrens_title; Credit_Foncier_de_France. URLs per item in gen_fi.py `sources`.

## Doubts / for the coordinator
- POLYMERIZATION (need 2, ww_now 0): decision 4.3 wants one wonder when a true anchor fits; I found none (Bakelite and
  linoleum are products, not monuments or single feats with a site), so both items are ordinary. Batch wonder share
  is still 28 percent.
- Great Eastern pedia gives Brunel's diary line "Say 600 ft x 65 ft x 30 ft" (from the source); 'x' used, no symbols.
- Workers' Educational Society: the source names it "German Workers Educational Association" (London, 1840s); the
  founding year 1840 is in the Schapper article only as the year he came to London - the pedia says no founding date.
- Steam Hammer Forge gives +10 pct sea unit production although the forge itself needs no coast (shafts and cranks);
  harmless inland, small value.
- Mounted Police Post sits at 19.79 (near p75) because one point of crime is worth much at this era; crime kept at -2.
- Art: buttons for all 29, splash for the 6 WW (and none for the 2 NW) in `_work\art_FI.tsv`.
