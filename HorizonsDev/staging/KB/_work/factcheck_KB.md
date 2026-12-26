# Batch KB - fact check of the 30 great works (r12-kb, 2026-12-01)

Every page below was fetched by me on 2026-12-01 with `_work\fetch_kb.py` (English Wikipedia API, plain-text extract;
one exception: the Code of Hammurabi in L. W. King's translation from the Avalon Project, Yale Law School,
`https://avalon.law.yale.edu/ancient/hamcode.asp`). The extracts are kept in `_work\sources\<title>.txt` (first line =
URL). The plan's history lines (`plan\wonders.tsv`, `true_history`) were treated as ideas: each claim is marked
**OK** (the source says it), **CORRECTED** (the source says otherwise; the text follows the source) or **DROPPED**
(not found in a fetched source; not used). The texts in `gen_kb.py` contain only OK or corrected claims.

Quotations: three real ones, each with its source - the Jerwan inscription (as quoted in "Jerwan"), Sima Qian on the
Zhengguo Canal (as quoted in "Zhengguo Canal"), law 53 of Hammurabi (L. W. King, Avalon). No invented epigraph.

| # | item | claim (plan line or my text) | status | source (`_work\sources\`) |
|---|---|---|---|---|
| 1 | Bahr Yussef | "waterway of Joseph", Nile to the Faiyum; once a natural distributary | OK | Bahr_Yussef |
| | | "c. 1850 BC, Twelfth Dynasty ... regulated at Lahun" | CORRECTED: Senusret II (d. c. 1878 BC) built a dike at El-Lahun and drainage canals, reclaiming land; his grandson Amenemhat III enlarged the canal ("King Moeris") | Senusret_II, Lake_Moeris, Amenemhat_III |
| | | still feeds the Faiyum today | OK | Bahr_Yussef |
| 2 | Sennacherib's Canal | 703-690 BC, water to Nineveh's gardens, from the Khenis gorge 50 km north | OK | Jerwan |
| | | "about two million dressed stones" | OK ("more than two million") | Jerwan |
| | | "the oldest known" aqueduct | CORRECTED to "some count it the oldest" | Jerwan ("Some consider it ...") |
| | | quotation "Over steep-sided valleys I spanned an aqueduct of white limestone blocks, I made those waters flow over it." | OK (translator not named on the page) | Jerwan |
| | | Palace without Rival; gardens with imported plants | OK | Sennacherib |
| 3 | Marib Dam | Wadi Adhanah, 8th century BC, about 580 m, packed earth, sluices, both sides watered | OK | Ma_rib_Dam |
| | | Himyarites 14 m, 100 km2 | OK | Ma_rib_Dam |
| | | "last breach c. AD 570 is remembered in the Qur'an" | CORRECTED: final breach 570 or 575, left unrepaired; the Qur'an (34:15-17) tells of the flood of the dam and the lost two gardens of Saba - scholars differ on which breach; the text says only "after a breach around 570 ... The Qur'an tells of the people of Saba, whose two gardens were lost to the flood of the dam" | Ma_rib_Dam |
| 4 | Zhengguo Canal | Zheng Guo of Han, the plot, Qin's reprieve, Jing to Luo, Guanzhong plain, "more than 300 li" | OK | Zhengguo_Canal, Zheng_Guo |
| | | "246 BC" | DROPPED (not in any fetched page) - "the third century BC" | Zheng_Guo |
| | | "about 150 km" | CORRECTED to Sima Qian's "more than 300 li" | Zhengguo_Canal |
| | | quotation "Qin became rich and strong, and in the end unified the feudal states." | OK (Sima Qian as quoted) | Zhengguo_Canal |
| 5 | Canal of the Pharaohs | Nile to the Red Sea via the Wadi Tumilat; probably begun by Necho II (r. 610-595 BC); Darius I's stelae record completion, other ancient authors say he failed; Ptolemy II's lock; Trajan to Old Cairo; reopened after the Arab conquest; closed 767 against a rebellion in Mecca and Medina | OK | Canal_of_the_Pharaohs |
| | | "opened by Darius I c. 500 BC" | CORRECTED (completion disputed; no date used) | Canal_of_the_Pharaohs |
| 6 | Hohokam Canals | Salt and Gila rivers; most complex canal network of the pre-contact Western Hemisphere; 800-1400; simple tools; a few feet of fall per mile | OK | Hohokam |
| | | "hundreds of kilometres" | OK ("hundreds of miles of canals") | Hohokam |
| | | 14th-century floods deepened the Salt River and cut off canal heads; abandoned | OK | Hohokam |
| | | "c. AD 600-1450"; "watered tens of thousands of hectares"; "Phoenix's first canals of 1868 reused their lines" | CORRECTED / DROPPED: 800-1400 used; area dropped; "later settlers renovated some, a portion renovated for the Salt River Project" used instead of the 1868 claim | Hohokam |
| 7 | Dike of Nezahualcoyotl | flood of 1442 or 1446, Moctezuma I asked Nezahualcoyotl (the "Poet-King") | OK | Nezahualcoyotl_tlatoani |
| | | "c. 1449" | CORRECTED to "in the 1440s" (built 1445 or 1449) | Nezahualcoyotl_tlatoani |
| | | about 16 km, Atzacoalco to Iztapalapa, wooden piles filled with rocks and sand, workers from the whole valley | OK | Nezahualcoyotl_tlatoani |
| | | brackish east, fresh spring water round Tenochtitlan | OK | Tenochtitlan |
| | | never failed in about 70 years; Cortes broke it in 1521 for his brigantines | OK | Nezahualcoyotl_tlatoani |
| 8 | Naviglio Grande | Ticino to Milan, 34 m fall over 49.9 km; begun 1177, dam 1179, hand-dug; Milan 1258; navigable 1272; mainly irrigation, 500 km2; salt, grain, wine, lumber; marble for the Duomo (begun 1386); last cargo 30 March 1979 | OK | Naviglio_Grande |
| | | "the marble came down it toll-free" | DROPPED (not in the page) | - |
| 9 | Westfriese Omringdijk | peat cultivation, subsidence, many small dikes joined, complete by 1250, 126 km, about 800 km2, the towns named, spared by the St. Lucia's flood of 1287 | OK | Westfriese_Omringdijk |
| | | "much of it still stands" | DROPPED (not stated) | - |
| 10 | Beemster Polder | river Bamestra became a lake joined to the Zuiderzee; windmills; refilled 1610 by a Zuiderzee breach; ring dike raised; dry 1612 and shared among investors; grid; Renaissance ideals (UNESCO criterion i); provisions for VOC voyages; World Heritage 1999 | OK | Beemster |
| | | Jan Leeghwater supervised the milling | OK (with the page's caution that he claimed more than he did) | Jan_Leeghwater |
| | | "1609-1612" | CORRECTED: drainage started 1607 (Leeghwater page) or about 1605 (Beemster page) - "early in the seventeenth century" | Beemster, Jan_Leeghwater |
| | | "70 square km", "43 windmills", "Amsterdam merchants" | DROPPED / CORRECTED ("private investors") | Beemster |
| 11 | Bedford Level | 1630 contract of the Earl of Bedford and the Adventurers, 95,000 acres; Bedford River about 21 miles (34 km), straight, Earith to Salters Lode, 1630-1636; Great Ouse shorter and steeper | OK | Old_Bedford_River, Bedford_Level_Corporation |
| | | "Vermuyden's two straight rivers, 1630-1653" | CORRECTED: no firm evidence that Vermuyden supervised the first river; he directed the second campaign from 1649/50 and cut the New Bedford River; the South Level was signed off in March 1652 (thanksgiving at Ely) | Old_Bedford_River, Cornelius_Vermuyden |
| | | fenmen against the works | OK (objectors broke dykes, filled channels, opened sluices; they had lost access to common land) | Old_Bedford_River |
| | | "lost their fishing and fowling" | DROPPED (not stated) | - |
| 12 | Upper Rhine Correction | Tulla, director of water and road building 1817; channels 200-250 m; cuts through bends, islands removed; 1817-1876 (the Tulla page: until 1879); Basel-Worms 355 to 275 km; water table down up to 16 m; floods reach the Middle Rhine faster | OK | Johann_Gottfried_Tulla, Upper_Rhine |
| | | "malaria receded" | DROPPED (only that Tulla died of malaria) | - |
| 13 | Manchester Ship Canal | Liverpool docks' and railways' charges; Act 1885; first sod 11 November 1887; 58 km from Eastham; opened 1 January 1894 (official opening 21 May); third-busiest port, about 60 km inland | OK | Manchester_Ship_Canal |
| | | "16,000 navvies" | CORRECTED: average 12,000, peak 17,000 | Manchester_Ship_Canal |
| | | "a hundred steam excavators" | CORRECTED: 97 steam excavators (and 180 locomotives) | Manchester_Ship_Canal |
| | | Barton Swing Aqueduct replaced the 1761 masonry aqueduct, swings for ships | OK | Barton_Swing_Aqueduct |
| 14 | Kiel Canal | 98 km Brunsbuettel to Holtenau; begun June 1887 at Holtenau; over 9,000 workers, eight years; opened by Wilhelm II 20 June 1895; widened 1907-1914 for dreadnoughts; saves 460 km; 32,000 ships a year | OK | Kiel_Canal |
| | | "the world's busiest artificial waterway" | CORRECTED to "one of the busiest" ("one of the world's most frequented") | Kiel_Canal |
| 15 | Gezira Scheme | "island"; between the Blue and White Nile; gravity; clay; long-staple cotton; first irrigated block 1914; Sennar Dam 1925, about 3 km; canals 4,300 km; tenant farms; Sudan Gezira Board from 1950; Managil extension early 1960s; 8,800 km2, about half of Sudan's irrigated land | OK | Gezira_Scheme, Sennar_Dam |
| 16 | Aswan High Dam | 1960-1970 with Soviet help; 7 km above the Low Dam; 3,830 m long, 111 m high; Lake Nasser; flood control and multi-year storage; power | OK | Aswan_Dam (page "Aswan High Dam") |
| | | "rock-fill" | CORRECTED to "embankment" | Aswan_Dam (page "Aswan High Dam") |
| | | "a lake 500 km long" | CORRECTED to "some 480 km" (479 km) | Lake_Nasser |
| | | "a hundred thousand Nubians resettled; Abu Simbel moved" | OK (100,000 to 120,000) | Aswan_Dam, Lake_Nasser |
| 17 | Grand Coulee Dam | gravity-canal "ditchers" vs high-dam "pumpers"; begun 1933; Roosevelt endorsed the high dam after his August 1934 visit; 168 m; completed 1942; wartime industry; 2,700 km2 irrigated; over 3,000 people relocated incl. Native Americans; no fish passage | OK | Grand_Coulee_Dam |
| | | "the largest concrete structure of its day" | DROPPED (not in the page) | - |
| 18 | All-American Canal | Imperial Valley, Alamo Canal mostly in Mexico; Boulder Canyon Project Act 1928 with Hoover Dam; built in the 1930s, John L. Savage, completed 1942; 132 km from the Imperial Dam; up to 740 m3/s; largest irrigation canal; only water source | OK | All_American_Canal |
| | | "132 km through dunes" | "through dunes" DROPPED from the text (not in the page; the splash brief keeps dunes as scenery) | - |
| 19 | Thames Barrier | flooding since Roman times; 1953 flood; Waverley Committee; GLC contracts 1974; 520 m; nine piers; rotating gates in sills on the river bed; first full trial 31 October 1982; opened 8 May 1984; 221 closures by July 2026 | OK | Thames_Barrier |
| | | "ten steel gates", "shell-roofed piers" | DROPPED from the text (gate count not stated; roofs only in the art brief) | - |
| 20 | Flevoland Polders | Zuiderzee Works; Afsluitdijk closed 1932 (live pedia of BUILDING_HZ_AFSLUITDIJK, 28 May 1932); eastern part 1957, southern 1968; surrounded by water to spare the mainland; by some definitions the largest artificial island; Lelystad after Cornelis Lely; Almere among the largest cities | OK | Flevopolder, Flevoland, Zuiderzee_Works |
| | | "1957 or 1955" (plan's open point) | RESOLVED: the Flevopolder page gives 1955 for the north-east part being drained and 1957 for its completion; the Flevoland page gives 1957 - the text says 1957 | Flevopolder, Flevoland |
| | | "970 square km" | DROPPED (not found) | - |
| 21 | MOSE | Experimental Electromechanical Module, allusion to Moses; 78 gates in four rows; Lido, Malamocco, Chioggia; compressed air; begun 2003; first raised against a high tide 3 October 2020; San Marco kept dry | OK | MOSE |
| 22 | The Sand Motor | 2011 (January-October), Ter Heijde - Kijkduin, South Holland; 21.5 million m3 from 5-10 km offshore; 128 ha hook; up to 1 km out; spread by wind, waves, tides; designed for up to 20 years, 2016: longer; older nourishments 1-2 million m3 every 3-5 years | OK | Sand_engine |
| 23 | Chek Lap Kok | hilly island of about 4 km2; flattened with Lam Chau 1992-1996; 12.48 km2; opened July 1998; busiest cargo airport, one of the busiest for passengers; replaced Kai Tak | OK | Chek_Lap_Kok, Hong_Kong_International_Airport |
| | | "three quarters of it land that had been sea" | CORRECTED: two thirds | Chek_Lap_Kok |
| 24 | Rhine-Main-Danube Canal | Fossa Carolina 793, its completion disputed; Ludwig Canal 1836-1846, beaten by the railways; 1960-1992, completed 25 September 1992; 171 km Bamberg - Nuremberg - Kelheim; 16 locks up to 25 m; summit 406 m above sea level on the European watershed | OK | Rhine_Main_Danube_Canal, Fossa_Carolina |
| | | "lift ships 406 m above the sea" | OK as "summit 406 metres above sea level" | Rhine_Main_Danube_Canal |
| 25 | Canal Inspectorate | Hammurabi c. 1792-1750 BC; his 33rd year named after the canal "Hammurabi (brings) abundance to the people" | OK | Hammurabi |
| | | law 53 (the lazy dam-keeper sold to replace the corn) - quoted | OK (L. W. King translation) | avalon_hamcode.html |
| | | "the gugallum inspected canals and dikes for the crown" | DROPPED (no fetched source) | - |
| 26 | Tribunal of Waters | every Thursday at noon before the cathedral's Doorway of the Apostles; nine canals of the Turia; syndics of the irrigation communities; bailiff's call; oral, in Valencian, no records; Islamic-period roots, traditional date 960 under Abd ar-Rahman III and al-Hakam II; among the oldest legal institutions of Europe still in operation; UNESCO 2009 | OK | Water_Tribunal_of_the_plain_of_Valencia, Plaza_of_the_Virgin |
| | | "eight elected farmers", "since at least the 13th century", "without appeal" | CORRECTED (nine canals) / DROPPED | - |
| 27 | Water Board | villages round Leiden working together; 1255 Count William II; heemraden; Rijnland the oldest water authority; dijkgraaf ("dike reeve"); taxes, penalties; 21 boards; elections; among the oldest democratic institutions | OK | Hoogheemraadschap_van_Rijnland, Water_board_Netherlands |
| 28 | Canal Commission | created by the New York legislature in March 1810 to explore a route; bipartisan; Morris, Van Rensselaer, Clinton among seven; construction approved 1817, begun 4 July 1817 at Rome; canal 584 km, opened 26 October 1825; tolls covered the debt in the first year; commissioner's office abolished 1876 | OK | Erie_Canal_Commission, Erie_Canal |
| | | "surveyed, financed and built the Erie Canal" | CORRECTED (the 1810 body explored and reported; construction was approved in 1817 with a Canal Fund) | Erie_Canal_Commission |
| 29 | Hydraulics Laboratory | Waterloopkundig Laboratorium, Delft, 1927, Rijkswaterstaat, J. Th. Thijsse, basement of the civil engineering building; wind-wave flume 1933; rivers, estuaries, coasts, dredging; advice on the Zuiderzee and Delta Works; Delft Hydraulics; Deltares 2008 | OK | Waterloopkundig_Laboratorium, Jo_Thijsse |
| | | "the closing of sea arms was rehearsed before a stone was sunk" | DROPPED (not stated in those words) | - |
| 30 | River Basin Authority | TVA created by Congress 1933; its purposes; Depression poverty; over 125,000 displaced; Lilienthal, a global model; Damodar Valley Corporation 1948 after a committee recommended a TVA-like body, a TVA engineer studied the river | OK | Tennessee_Valley_Authority, Damodar_Valley_Corporation |
| | | "copied ... to the Volta" | DROPPED (the Volta River Authority, 1961, exists, but no fetched page calls it a copy of the TVA) | Volta_River_Authority |

Living persons: none named in any text (Thijsse d. 1984; the Sand Motor's inventor, living, is not named; the Chek
Lap Kok terminal's architect, living, is not named). Living institutions appear only in history (Rijnland, TVA, Damodar
Valley Corporation, Deltares) - the items carry generic names ("Water Board", "River Basin Authority", "Hydraulics
Laboratory").
