# Batch PC - wonders of East and Central Asia (round 11 "Grandeur")

Author: r11-pc, 2026-11-28. Generator `_work\gen_pc.py` (ONE table; XML, texts, art requests written from it),
verifier `_work\verify_pc.py`, fact check `_work\factcheck_PC.md`.

## 1. The list (planned first; numbers and texts in the generator)

| # | Type | display name | kind | era | technology (live column) | gate | one-line effect |
|---|---|---|---|---|---|---|---|
| 1 | BUILDING_HZ_MOGAO_CAVES | Mogao Caves | WW | Classical | TECH_MEDITATION (35) | - | culture, Great Artist points, visitors (cave temples and the Library Cave) |
| 2 | BUILDING_HZ_LINGQU_CANAL | Lingqu Canal | WW | Classical | TECH_CANAL_SYSTEMS (40) | river | food and production, Engineer (the supply canal of the Qin conquest) |
| 3 | BUILDING_HZ_ZHANG_HENG_SEISMOSCOPE | Zhang Heng's Seismoscope | WW | Classical | TECH_ANCIENT_MACHINERY (36) | - | research and espionage (news of a distant earthquake before the messenger) |
| 4 | BUILDING_HZ_ZHAOZHOU_BRIDGE | Zhaozhou Bridge | WW | Medieval | TECH_ENGINEERING (46) | river | trade route, richer routes, production |
| 5 | BUILDING_HZ_YINGXIAN_PAGODA | Yingxian Wooden Pagoda | WW | Medieval | TECH_ARCHITECTURE (48) | - | culture, happiness, Great Artist points |
| 6 | BUILDING_HZ_SILVER_TREE_KARAKORUM | Silver Tree of Karakorum | WW | Medieval | TECH_CLOCKWORKS (52) | - | happiness, gold, foreign trade (the khan's court of envoys) |
| 7 | BUILDING_HZ_YASAWI_MAUSOLEUM | Mausoleum of Khoja Ahmed Yasawi | WW | Medieval | TECH_HZ_PILGRIMAGE (48) | - | pilgrims: happiness, culture, Great Prophet points |
| 8 | BUILDING_HZ_JIKJI | Jikji | WW | Renaissance | TECH_PRINTING_PRESS (57) | - | research, Great Scientist points, education (metal movable type) |
| 9 | BUILDING_HZ_REGISTAN | Registan of Samarkand | WW | Renaissance | TECH_HUMANISM (57) | - | research bonus, Scientist slots, culture (three madrasas) |
| 10 | BUILDING_HZ_HWASEONG_FORTRESS | Hwaseong Fortress | WW | Renaissance | TECH_HZ_BASTION_FORTIFICATION (58) | - | city defence, Great Engineer points |
| 11 | BUILDING_HZ_TOMIOKA_SILK_MILL | Tomioka Silk Mill | WW | Industrial | TECH_INDUSTRIAL_LIFESTYLE (70) | - | production bonus, gold, Great Engineer points |
| 12 | BUILDING_HZ_TRANS_SIBERIAN_RAILWAY | Trans-Siberian Railway | WW | Industrial | TECH_CIVIL_ENGINEERING (77) | - | +2 trade routes, richer routes, production, gold (review: the trade route in every city was made local) |
| 13 | BUILDING_HZ_MEIJI_JINGU | Meiji Jingu | WW | Industrial | TECH_HZ_PUBLIC_PARKS (81) | - | the planted forest: happiness, health, cleaner air, culture |
| 14 | BUILDING_HZ_TANEGASHIMA_SPACE_CENTER | Tanegashima Space Center | WW | Atomic | TECH_SATELLITES (96) | coast | research, production, faster space projects |
| 15 | BUILDING_HZ_AKASHI_KAIKYO_BRIDGE | Akashi Kaikyo Bridge | WW | Atomic | TECH_HZ_EARTHQUAKE_ENGINEERING (97) | coast | two trade routes, gold, happiness |
| 16 | BUILDING_HZ_FAST_TELESCOPE | FAST Radio Telescope | WW | Information | TECH_HZ_MULTI_MESSENGER_ASTRONOMY (draft must, RZ) - live fallback TECH_EXOPLANET_DISCOVERY (108) | - | research and research bonus, Scientists |
| 17 | BUILDING_HZ_HONG_KONG_ZHUHAI_MACAO_BRIDGE | Hong Kong-Zhuhai-Macao Bridge | WW | Information | TECH_MARINE_ARCHITECTURE (119) | coast | trade routes, foreign trade, gold |
| 18 | BUILDING_HZ_SOUTH_NORTH_WATER_TRANSFER | South-North Water Transfer | WW | Information | TECH_ECOLOGICAL_ENGINEERING (110) | river | +1 health in every city, food |
| 19 | BUILDING_HZ_SHANGHAI_TOWER | Shanghai Tower | WW | Information | TECH_MEGACITIES (117) | city > 20 citizens | gold, culture, happiness |
| 20 | BUILDING_HZ_SPRING_TEMPLE_BUDDHA | Spring Temple Buddha | WW | Information | TECH_INFORMATION_LIFESTYLE (105) | - | religion-themed: happiness, culture, Great Prophet points, visitors |
| 21 | BUILDING_HZ_HANLIN_ACADEMY | Hanlin Academy | NW | Medieval | TECH_HZ_CHANCERY (54) | - | research, Great Statesman points |
| 22 | BUILDING_HZ_KYUJANGGAK | Kyujanggak | NW | Renaissance | TECH_HZ_ENCYCLOPEDISM (65) | - | research, education, Great Scientist points |
| 23 | BUILDING_HZ_IWAKURA_MISSION | Iwakura Mission | NW | Industrial | TECH_FOREIGN_POLICY (79) | - | research bonus, foreign trade, Great Statesman points |
| 24 | BUILDING_HZ_AKADEMGORODOK | Akademgorodok | NW | Atomic | TECH_HZ_BIG_SCIENCE (89) | - | research, Scientist slots, education |

Counts: World Wonders Classical 3, Medieval 4, Renaissance 3, Industrial 3, Atomic 2, Information 5 (= 20);
National Wonders Medieval, Renaissance, Industrial, Atomic (= 4). Religion-themed after the Renaissance: Meiji
Jingu (Industrial), Spring Temple Buddha (Information). Columns with no building today that get one: 70
(Industrial Lifestyle), 105 (Information Lifestyle). One wonder per technology in the batch.

## 2. What already exists (searched, so NOT made here)

Registry `content\r11\names_existing_r11.tsv` (buildings of every class) and the round-11 draft / scout pages:
Great Wall of China, Forbidden Palace, Terracotta Army, Silk Road, The Grand Canal, Dujiangyan Irrigation System,
Su Song's Workshop, Porcelain Tower, Six Harmonies Pagoda, Temple of Heaven, Palace of Potala, Shaolin Temple,
White Deer Grotto Academy, Confucian School, Zheng He's Voyage, Three Gorges Dam, Bank of China Tower, Taipei
101, Shanghai Maglev, YUTU, The AlphaGo Match; Korea: Cheomseongdae, Tripitaka Koreana; Japan: Nara's Giant
Buddha, Itsukushima Shrine, Himeji Samurai Castle, Matsumoto Castle, Tokaido Shinkansen, Chuo Shinkansen, Tokyo
Tower, Tokyo Sky Tree, Tsukiji Fish Market; Russia / Central Asia: Baikonur Cosmodrome, The Kremlin, saga event
"The Sextant of Samarkand", Ulugh Beg (unit, great person); Imperial Kilns of Jingdezhen (round 7 TK).
Claimed by round-11 threads in `TECH_DRAFT_R11.tsv` (left to them): Gaocheng Astronomical Tower and Dunhuang Star
Chart (RZ), Hall of the Wujing Zongyao (RP), Arzhan Kurgan (RH), Hunminjeongeum (RL), Tower of the Sun (RE),
Ago Bay Pearl Farms (RJ), Khorgos Gateway (RU), Fan Zhongyan's charitable estate (RA). Ulugh Beg's observatory
is not made (the Dome thread's Naked-Eye Observatories names Samarkand); the Registan is the madrasa square.

Names passed through `python tools\names_r11.py --mine PC` (all "free"): the 24 names above and the other names
Dunhuang Caves, Thousand Buddha Caves, Magic Canal, Anji Bridge, Sakyamuni Pagoda, Fogong Temple, Silver
Fountain, Yasawi, Heungdeoksa, Suwon, Tomioka, Siberian Railway, Great Siberian Way, Meiji Shrine, Tianyan, Sky
Eye, Aperture Spherical Telescope, Pearl Bridge, Water Diversion, Zhongyuan Buddha, Hanlin, Royal Library, Ulugh
Beg Madrasa, Sher-Dor; also considered and free: Earth Simulator, Uchinoura, Seikan Tunnel, Dejima, Katsura,
Seokguram, Leshan Giant Buddha, Gur-e Amir.

## 3. Decisions

- Most homes are LIVE technologies at column 35+ (cut-off 24). One wonder (FAST) names a round-11 `must`
  technology as its true home (TECH_HZ_MULTI_MESSENGER_ASTRONOMY: pulsar timing for gravitational waves); the
  generator uses the live fallback TECH_EXOPLANET_DISCOVERY automatically while `TECH_PLAN_R11.tsv` lacks it.
- Prices: rule_WW / rule_NW of `content\r8\cost_levels_r8.tsv` at the technology's cost_col
  (`content\r7\cost_columns.tsv` for live technologies, the plan's cost_col for plan technologies), read at
  generation time.
- Value: every World Wonder is checked against its era's core median per 1,000 hammers with the model of
  `tools\wonder_rebalance.py` (verifier).
- No obsolescence (wonders); no living company named as an item (RIKEN was replaced by the Iwakura Mission).

## 4. What was made

Generated table: `_work\table_pc.md` (name, Type, class, era, technology and cost_col, gate, cost, effect).
Value per 1,000 hammers against the era's core median (`verify_pc.py`, model of `tools\wonder_rebalance.py`):
every World Wonder is above it (lowest margins: Hong Kong-Zhuhai-Macao Bridge 3.78 vs 3.49, Lingqu Canal 8.23 vs
7.97, Tanegashima 5.58 vs 5.24). Pedia texts 119-139 words, Strategy texts without numbers.

## 5. Sources

Every date, place and number in the pedia texts, with the sources checked on 2026-11-28 (web; a second source
for each in `_work\factcheck_PC.md`). "Wikipedia" = the English article of that name.

- BUILDING_HZ_MOGAO_CAVES: UNESCO World Heritage List 440 (492 caves, ~45,000 m2 murals, 2,000+ painted
  sculptures, first caves 366, inscribed 1987); British Library IDP "The Diamond Sutra" (colophon 868); Getty, "14
  facts about the cave temples of Dunhuang" (Wang Yuanlu, Library Cave 1900, ~50,000 manuscripts).
- BUILDING_HZ_LINGQU_CANAL: Wikipedia "Lingqu" (214 BC, Qin Shi Huang, Shi Lu, Xiang and Li, 36.4 km, oldest
  contour canal, the ploughshare divider); EBSCO Research Starters "China's Lingqu Magic Transport Canal"
  (supply of the Baiyue campaign, conquest of Lingnan).
- BUILDING_HZ_ZHANG_HENG_SEISMOSCOPE: Wikipedia "Zhang Heng" and EBSCO Research Starters "Zhang Heng" (presented
  132 at Luoyang, houfeng didong yi, eight dragons and toads, the earthquake of 138 reported days later from
  Longxi per the Hou Hanshu; no remains survive).
- BUILDING_HZ_ZHAOZHOU_BRIDGE: ASCE Historic Civil Engineering Landmark "Zhaozhou Bridge" (37 m span, oldest
  open-spandrel arch bridge); Wikipedia "Anji Bridge" (595-605, Sui, Li Chun, Xiao River, Zhao County, four open
  spandrel arches).
- BUILDING_HZ_YINGXIAN_PAGODA: Wikipedia "Pagoda of Fogong Temple" (1056, Liao, Emperor Daozong, grandmother's
  family home, 67.31 m, 54 kinds of bracket arms, five visible + four hidden storeys); China Daily 2025-07-25
  "Wooden pagoda stands test of time" (67.31 m, oldest and tallest wooden pagoda).
- BUILDING_HZ_SILVER_TREE_KARAKORUM: William of Rubruck's Itinerarium (tr. W. W. Rockhill, 1900) as quoted in The
  Public Domain Review, "The Khan's Drinking Fountain" (2019); Wikipedia "Guillaume Boucher" (Parisian goldsmith,
  captured in Hungary/Belgrade, the four lions, four drinks, angel with trumpet, man hidden beneath); Rubruck at
  Karakorum 1254.
- BUILDING_HZ_YASAWI_MAUSOLEUM: UNESCO World Heritage List 1103 and its nomination file (Timur 1389-1405,
  unfinished portal, 46 x 63 m, rooms incl. mosque and library, model for Timurid architecture, inscribed 2003);
  Wikipedia "Mausoleum of Khoja Ahmed Yasawi" (Yasawi d. 1166, the regional tradition of three pilgrimages to
  Turkistan equal to the hajj; dome among the largest in Central Asia).
- BUILDING_HZ_JIKJI: Bibliotheque nationale de France, "Jikji, a treasure of the world of printing" (printed 1377
  at Heungdeoksa, Cheongju, movable metal type, second volume in the BnF, 78 years before the Gutenberg Bible);
  UNESCO Memory of the World nomination "Baegun hwasang chorok buljo jikji simche yojeol vol. II" (Baegun d. 1374,
  disciples Seokchan and Daljam, nun Myodeok; listed 2001).
- BUILDING_HZ_REGISTAN: Wikipedia "Registan" (Ulugh Beg Madrasa 1417-1420, Sher-Dor 1619-1636, Tilya-Kori
  1646-1660, Yalangtush Bahadur, Tilya-Kori as main mosque); Orexca "Registan square" (inscriptions date the
  Sher-Dor portal; lions/tigers and suns on the portal). "Said to have lectured there himself" is tradition and is
  worded so.
- BUILDING_HZ_HWASEONG_FORTRESS: UNESCO World Heritage List 817 / Wikipedia "Hwaseong Fortress" (1794-1796, King
  Jeongjo, tomb of Crown Prince Sado, Hwaseong Seongyeok Uigwe 1801, reconstruction from it, inscribed 1997); ASCE
  landmark "Hwaseong Fortress" and Korea Herald (Jeong Yak-yong, geojunggi crane, 5.74 km wall).
- BUILDING_HZ_TOMIOKA_SILK_MILL: Wikipedia "Tomioka Silk Mill" (1872, Paul Brunat, 300 reels, Odaka Yu aged 14,
  privatised 1893, closed 1987, World Heritage 2014); Japan Tourism Agency multilingual database (MLIT) "Director's
  House (Paul Brunat)".
- BUILDING_HZ_TRANS_SIBERIAN_RAILWAY: Encyclopaedia Britannica "Trans-Siberian Railroad" (begun 1891, Vladivostok
  ceremony by Tsarevich Nicholas, Witte, Baikal ferries, Circum-Baikal line, Chinese Eastern shortcut, Amur line
  1916, 9,288 km); History Today "The Trans-Siberian Railway" (Khabarovsk bridge 1916). The ceremony date is given
  as May 1891 only (19 May Julian = 31 May Gregorian).
- BUILDING_HZ_MEIJI_JINGU: Meiji Jingu, "Establishment of Meiji Jingu" and "Forest" pages (dedicated 1 November
  1920, ~100,000 trees donated from all over Japan, 365 species, young volunteers); Nippon.com "Creating Serenity:
  The Construction of the Meiji Shrine Forest" (Honda Seiroku, Hongo Takanori, Uehara Keiji, self-renewing
  forest); Wikipedia "Meiji Shrine" (destroyed 1945, rebuilt 1958; most visitors at hatsumode).
- BUILDING_HZ_TANEGASHIMA_SPACE_CENTER: JAXA "History of NASDA" (NASDA and Tanegashima Space Center October 1969;
  H-II launch facility); Wikipedia "Tanegashima Space Center" / "Yoshinobu Launch Complex" (first launch N-I /
  Kiku 1, 9 September 1975; first H-II 3 February 1994; largest launch site of Japan; "most beautiful rocket launch
  site"); H-IIA launches of Akatsuki (Venus, 2010) and Hayabusa2 (2014), H-IIB launches of HTV.
- BUILDING_HZ_AKASHI_KAIKYO_BRIDGE: Encyclopaedia Britannica "Akashi Kaikyo Bridge" (opened 5 April 1998, central
  span 1,991 m, the 1995 earthquake moved the towers more than a metre apart); Wikipedia "Akashi Kaikyo Bridge"
  (record until the 1915 Canakkale Bridge, March 2022; no substantial damage; Kobe-Awaji-Naruto road to Shikoku via
  the Ohnaruto Bridge).
- BUILDING_HZ_FAST_TELESCOPE: Chinese Academy of Sciences news 2016-09-26 and NPR 2016-09-25 (completed 25
  September 2016, Pingtang County, Guizhou, last of 4,450 panels installed 3 July 2016); Nature Astronomy
  s41550-016-0012 (Nan Rendong; cable-net active surface; feed cabin on six towers); Nan Rendong died 15 September
  2017 (CAS obituary); CPTA result in Research in Astronomy and Astrophysics, 29 June 2023 (Science and
  Technology Daily 2023-07-13). Name Tianyan = "Sky Eye".
- BUILDING_HZ_HONG_KONG_ZHUHAI_MACAO_BRIDGE: Wikipedia "Hong Kong-Zhuhai-Macau Bridge" (construction from December
  2009, opened 23 October 2018, 55 km, three cable-stayed bridges, 6.7 km undersea tunnel between two artificial
  islands, 120-year design life); TunnelTalk (immersed tube 5.6 km portal to portal); World Economic Forum 2018-10.
- BUILDING_HZ_SOUTH_NORTH_WATER_TRANSFER: Wikipedia "South-North Water Transfer Project" (2002 master plan,
  eastern route along the Grand Canal from 2013, central route from the raised Danjiangkou Reservoir, 12 December
  2014, tunnels under the Yellow River, ~330,000 relocated); Circle of Blue / China Daily (1,432 km).
- BUILDING_HZ_SHANGHAI_TOWER: Architectural Record "Shanghai Tower" (120-degree twist, double skin, turbines for
  the exterior lighting, 24 percent wind-load cut); CTBUH Skyscraper Center (632 m, completed 2015, tallest in
  China); Urban Land Institute case study (nine zones of 12-15 floors with atria).
- BUILDING_HZ_SPRING_TEMPLE_BUDDHA: Wikipedia "Spring Temple Buddha" (Vairocana, Fodushan Scenic Area, Zhaocun,
  Lushan County, Henan; copper, 1,100 cast pieces; completed 2008; statue 128 m on a lotus throne, total 208 m after
  the hill was reshaped; tallest statue until the Statue of Unity, October 2018; named after the Tianrui hot
  spring). The statue's height is stated as 128 m (the Wikipedia infobox); some pages give 128 m excluding the
  throne - the text avoids the throne's height.
- BUILDING_HZ_HANLIN_ACADEMY: Encyclopaedia Britannica "Hanlin Academy" (c. 712-1911, Emperor Xuanzong, drafting
  of edicts, top examination graduates, histories and compilations); Wikipedia "Hanlin Academy" (Ming / Qing role;
  the library fire of June 1900 during the siege of the legations that destroyed most of the Yongle
  Encyclopedia). The often quoted founding year 738 is NOT used (sources give 708 or c. 712).
- BUILDING_HZ_KYUJANGGAK: Wikipedia "Kyujanggak" and Korea Times 2011-06-17 (founded 1776 by King Jeongjo in
  Changdeokgung, royal library and research institute, Oegyujanggak on Ganghwa 1782, Kyujanggak Institute for
  Korean Studies, Seoul National University); "to recruit gifted officers": Wikipedia "Kyujanggak"; new metal
  types of his reign (Imjin-ja 1772, Jeongni-ja 1795; from memory, the text says only "newly cast metal type").
  The appointment of scholars of secondary birth (seoeol) could not be confirmed in this session and was taken
  OUT of the text.
- BUILDING_HZ_IWAKURA_MISSION: Wikipedia "Iwakura Mission" (sailed 23 December 1871, returned 13 September 1873,
  Kido, Okubo, Ito; the five girls incl. Tsuda Umeko aged six; Kume Kunitake's five-volume record 1878); Keio
  University lecture record 2024-02 (46 delegates, 18 attendants, 43 students; treaty revision failed).
- BUILDING_HZ_AKADEMGORODOK: Encyclopaedia Britannica "Akademgorodok" (1957, Siberian Branch, Novosibirsk State
  University 1959); Wikipedia "Akademgorodok" (Lavrentyev first chairman, ground broken 1958, Ob reservoir); Soviet
  History (MSU) "The Founding of Akademgorodok in Siberia" (1960s intellectual climate).

## 6. Unsure / for the coordinator

- FAST stands on its live fallback TECH_EXOPLANET_DISCOVERY (live 108) until `TECH_PLAN_R11.tsv` holds
  TECH_HZ_MULTI_MESSENGER_ASTRONOMY; the generator then moves it (and its price) by itself. If the Dome thread
  (RZ) wants FAST as its own Multi-Messenger wonder, PC gives it up.
- Hong Kong-Zhuhai-Macao Bridge, Shanghai Tower and South-North Water Transfer are recent works of the People's
  Republic; the texts are neutral and name the costs (relocations) plainly. No brand or living company is an item
  name; the Shanghai Tower text names neighbouring towers only as buildings.
- Spring Temple Buddha and Meiji Jingu are working places of worship; described from the shrines' / temple's
  own self-descriptions and neutral references.

## 7. For other batches (ideas not made here)

- Projects (JB): the Yongle Encyclopedia (1403-1408) or the Siku Quanshu (1773-1782) as a compilation project.
- Threads: Ulugh Beg's observatory (RZ, Naked-Eye Observatories); Lake Biwa Canal and the Keage hydroelectric
  station (1890-1891, Kyoto); Seikan Tunnel (1988); Earth Simulator (2002, climate modelling); KSTAR / EAST
  tokamaks; Super-Kamiokande (LQ); Baikal-GVD neutrino telescope (LQ / RZ); Dejima (RO, Free Ports); Katsura
  Imperial Villa (RE, Pleasure Gardens); Erdene Zuu monastery (1585).

## 8. Review (r11-rev-w1, 2026-11-28)

`_work\review_PC.md`: the Trans-Siberian Railway's trade route in every city made local (no live Industrial World
Wonder gives one; same ruling as PA's Hejaz Railway); five text details corrected against fetched pages (FAST's
first light, its pulsar count, Kyujanggak's metal type dropped, Akademgorodok's freer early years, the bridge's
inauguration day); art briefs now start with "era; place;" (ART_BRIEF_R11 4). Precedents of the remaining
empire-wide line, the South-North Water Transfer's +1 health in all cities: Proetomic Encyclopedia (+2) and CRISPR
Toolkit (+1), both Information-era World Wonders. FAST now stands on its true home
TECH_HZ_MULTI_MESSENGER_ASTRONOMY (the plan holds it since 2026-11-28 07:26; cost_col 95, Information).
