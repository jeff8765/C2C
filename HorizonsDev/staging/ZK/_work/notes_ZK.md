# Batch ZK - round 14 "Cavalcade", Part II infill F3 (r14-infill-a, 2026-12-05)

15 ordinary Earth buildings on thin LIVE pack technologies, columns 86-95 (late Industrial). Plan rows: code F3 of
`plan\infill_r14.tsv`. Files: `Modules\Horizons\Horizons_ZK_CIV4BuildingInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_ZK_CIV4GameText.xml`, `_work\art_ZK.tsv`, all from `_work\gen_zk.py` (writer
`_work\emit_infill.py`, same as ZI / ZJ). Checks: `validate_r14.py` ERRORS 0 WARNINGS 1 (the ZL edge below);
`cost_r14.py check` 0 lines; `names_r14.py --batch ZK` 0 clashes; `_work\verify_infill.py ZK` 0 FAIL, 2 NOTE (same edge).

## 1. The list

| Type | name | tech (col, price) | gates | effects |
|---|---|---|---|---|
| BUILDING_HZ_XRAY_TUBE_WORKS | X-Ray Tube Works | XRAYS (86, 800) | Glassware + power | +2 prod, +1 health, +1 gold, air pollution 1 |
| BUILDING_HZ_TRANSFORMER_WORKS | Transformer Works | ALTERNATING_CURRENT (86, 800) | Factory | +5 percent prod, +1 gold, flammability 2 once |
| BUILDING_HZ_CANAL_PILOT_STATION | Canal Pilot Station | SHIP_CANALS (86, 800) | coastal | +3 gold, sea free XP 2 |
| BUILDING_HZ_SWING_BRIDGE | Swing Bridge | SHIP_CANALS (86, 800) | coastal | +1 trade route, +1 prod |
| BUILDING_HZ_TANK_FARM | Tank Farm | PETROCHEMICALS (90, 870) | Oil or Petroleum Products | +3 prod +1 gold, water pollution 2, flammability 8 once |
| BUILDING_HZ_DIVER_TRAINING_SCHOOL | Diver Training School | HELMET_DIVING (92, 870) | coastal | +2 gold, sea production +10 percent, education 2 |
| BUILDING_HZ_CHILLED_WATER_PLANT | Chilled Water Plant | AIR_CONDITIONING (92, 870) | power | +1 health +1 happy +1 gold, air pollution 1 |
| BUILDING_HZ_RAILHEAD_STOCKYARDS | Railhead Stockyards | RANCHING (94, 870) | Cattle | +2 prod +2 gold, disease 3, water pollution 1 |
| BUILDING_HZ_CARBON_ELECTRODE_WORKS | Carbon Electrode Works | ARC_LIGHTING (95, 870) | Factory | +2 prod +2 gold, air pollution 3 |
| BUILDING_HZ_FILM_ARCHIVE | Film Archive | DOCUMENTARY_FILM (95, 870) | Sound Archive | +3 culture +1 research, education 3, tourism 1, flammability 5 once; obsolete at VIDEOTAPE -> Television Archive (ZL) |
| BUILDING_HZ_SEED_TESTING_STATION | Seed Testing Station | MENDELIAN_INHERITANCE (95, 870) | - | +2 research, iFoodKept 5, education 2 |
| BUILDING_HZ_CRYOGENIC_LABORATORY | Cryogenic Laboratory | GAS_LIQUEFACTION (95, 870) | University | +4 research, GP scientist 1, education 3 |
| BUILDING_HZ_CHILDRENS_AID_SOCIETY | Children's Aid Society | CHILD_PROTECTION (95, 870) | - | +1 happy -1 gold, growth rate -5, crime -6, education 2 |
| BUILDING_HZ_CANAL_COLONY | Canal Colony | PERENNIAL_IRRIGATION (95, 870) | fresh water | +2 gold +1 prod, growth rate -5 |
| BUILDING_HZ_HEADWORKS | Headworks | PERENNIAL_IRRIGATION (95, 870) | river | river tiles +1 food, -1 gold, preparedness 3 |

Renamed (generator RENAMED map, claimed names): "Diving School" -> "Diver Training School", "Stockyards" ->
"Railhead Stockyards" (the names claimed for ZK at the start; plan tech unchanged).

## 2. Chain - CROSS-BATCH (coordinator decides)

Film Archive: plan "upgrades from Sound Archive line; obsoletes into Television Archive". Done as
`PrereqInCityBuildings BUILDING_HZ_SOUND_ARCHIVE` (live, never obsoletes) and `ObsoleteTech TECH_HZ_VIDEOTAPE` (live col 115;
the Television Archive's own tech), `ObsoletesToBuilding` + `ReplacementBuildings BUILDING_HZ_TELEVISION_ARCHIVE`
- a Type of batch ZL (r14-infill-b), exactly as `ZL\_work\notes_ZL.md` asks of ZK. validate_r14 warns (R11-F4):
**ZK and ZL must be installed and removed together.** If the coordinator will not tie them, delete the `obs=` line's
2nd / 3rd items in `gen_zk.py` (keep ObsoleteTech) and re-run. VIDEOTAPE (live col 115) is right of DOCUMENTARY_FILM (95), so the archive has a life.

## 3. Numbers and neighbours (nb.py; `ZI\_work\nb3.txt`)

Prices 800 (col 86) / 870 (cols 90-95) = REG at cost_col. Neighbours on the same tech: Radiology Clinic health 2
{-5 3} doctor (X-rays); Substation power prod +5 percent (AC); col-86 Time Service Office {3} +1 percent gold, Factory
Time Clock prod +5 percent (Ship Canals has none); Steam Cracker prod 4 {4} plastic (Petrochemicals); Recompression
Chamber health 2 {0 1} doctor; Cooling Centre health 2 happy 1 prep 5; Estancia prod 1 {3} with Cattle; Arc Light
Station prod +5 percent crime -8; Newsreel Theatre happy 1 {2 0 2 2} edu 4; Plant Breeding Station food 2 {0 2};
Air Separation Plant prod 3 health 1; Juvenile Court happy 1 crime -10 edu 5; col 95 Dredge Yard prod 2 trade +10 sea
+10 (Perennial Irrigation has none). Every ZK building is at or below these.

## 4. Food rule

No flat food. Headworks = +1 food on RIVER tiles (as ZI's Sluice House; precedent the core Noria). Seed Testing
Station = iFoodKept 5 (plan said "food"; the live Plant Breeding Station's flat food is not copied). Railhead
Stockyards: the plan's "food" dropped (production and gold only). Children's Aid Society and Canal Colony use
`iPopulationgrowthratepercentage -5` (faster growth, no food or population added; 42 live ordinary buildings use the tag,
e.g. Fertility Clinic -5). Coordinator: say if growth-rate counts as a food gift under THREAD_NOTES_R11 9.

## 5. Doubts

- Seed Testing: plan "Tharandt 1869"; the fetched pages give only "Nobbe's Statute concerning the Testing of
  Agricultural Seeds of August 1869" (ISTA page reference) - Tharandt and Nobbe's role are not claimed.
- Stockyards: plan "Chicago 1865" used (Union Stock Yards, Christmas Day 1865) beside Abilene 1867 (the railhead).
- Canal Pilot / Swing Bridge: "naval movement" has no building tag; pilots get sea free XP 2.
- Film Archive: "national film archives, 1930s" told through FIAF 1938 and its four founders.
- Diver Training School: no source on diving schools themselves; the pedia tells the dress and the Deanes only.
- Chilled Water Plant: "in hot cities" has no clean condition; flat health / happiness, power required.

## 6. Sources (fetched 2026-12-05; copies in `ZK\_work\src\`; en.wikipedia.org/wiki/...)

X-ray_tube (Roentgen 8 Nov 1895, Crookes cold cathode to the 1920s, Coolidge 1913 tungsten hot cathode, radiography).
Transformer (Gaulard and Gibbs 1882 London, Turin 1884, ZBD autumn 1884, Blathy closed cores / Zipernowsky parallel /
Deri experiments, first five units 16 Sep 1884, 1885 constant-potential). Maritime_pilot (Greece and Rome, local
knowledge, pilot boats, Panama full responsibility); Kiel_Canal (98 km, Brunsbuttel-Holtenau, 1887-1895, 1907-1914,
busiest, pilots and canal helmsmen). Swing_bridge (pivot, quarter turn, gate type, Tyne 85.7 m, Manchester Ship Canal,
Barton Swing Aqueduct, El Ferdan 340 m). Oil_terminal (tank farm = oil terminal, equipment, location, pits, Shukhov
1883, Branobel, tables); Tank_farm (disambiguation). Standard_diving_dress (definition, Deane 1820s, Whitstable 1829,
Royal George 1834 28 cannon, salvage). District_cooling (principle, Paris network 1991, Les Halles 2006 44 + 13 MW,
single operator, climate plan). Abilene,_Kansas (Kansas Pacific 1867, McCoy 250 acres, Drover's Cottage, 2,000 head,
spur, 5 Sep 1867 twenty cars, Chisholm Trail 1867-1871); Union_Stock_Yards (1865 railroads, marshland, Christmas Day,
hog butcher, closed 30 July 1971). Arc_lamp (Davy, first practical electric light, rods touched and drawn apart, burn
away, Yablochkov candle, 1870s streets, incandescent replaced). Film_preservation (nitrate, crumbled, acetate vinegar
syndrome, colour fading); International_Federation_of_Film_Archives (Paris 1938, four founders). Seed_testing (tests,
TZ 24-48 h); International_Seed_Testing_Association (1924, Nobbe statute August 1869). Heike_Kamerlingh_Onnes (1882
Leiden, 1904 laboratory, 10 July 1908 helium, Hampson-Linde, 1.5 K, 1911 mercury 4.2 K, Nobel 1913, laboratory named).
Children's_Aid (1853 Brace, Yale, slum children, institutions, orphan trains 1854-1929 250,000, industrial schools,
school lunches, dental clinics). Punjab_Canal_Colonies (definition, river difficulties, nine colonies 1885-1940,
Sidhnai 1886-1888 176,702 acres 2,705 settlers 50 acres, Chenab 1892 Lyallpur, chak). Barrage_(dam) (definition,
etymology, Delta Barrage 1833-1862 Linant de Bellefonds, Mougel); Delta_Barrage (poor foundations, 1880s repairs,
cotton crop doubled, lifting costs).

Reviewed 2026-12-05 by r14-rev-f: see review_ZK.md (growth-rate lines removed, Transformer Works needs power, Canal Pilot and Swing Bridge texts no longer retell the Kiel / Manchester canal wonders).

