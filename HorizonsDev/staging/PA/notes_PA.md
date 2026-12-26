# Batch PA - wonders of Africa and the Near East (round 11 "Grandeur")

Author: r11-pa, 2026-11-28. Generator `_work\gen_pa.py` (ONE table); verifier `_work\verify_pa.py`; fact check
`_work\factcheck_PA.md`. Helpers (read-only): `_work\techlist_pa.py` (live techs of column 25+ with cost_col and
wonder counts -> `techs_live.tsv`), `_work\wwsearch_pa.py` (every building by name AND pedia text).

## 1. The list (planned first; columns = LIVE iGridX)

| # | Type | name | kind | technology (live col) | gate | the one effect |
|---|---|---|---|---|---|---|
| 1 | BUILDING_HZ_PYRAMIDS_OF_MEROE | Pyramids of Meroe | WW Classical | TECH_HZ_MAUSOLEA (plan) / fallback TECH_CLASSICAL_LIFESTYLE (34) | desert vicinity | royal necropolis: culture, happiness |
| 2 | BUILDING_HZ_STELAE_OF_AKSUM | Stelae of Aksum | WW Classical | TECH_GEOMETRY (36) | - | monuments of a trading kingdom: culture, gold, trade route |
| 3 | BUILDING_HZ_WATERWORKS_OF_SHUSHTAR | Waterworks of Shushtar | WW Classical | TECH_WATERWHEELS (43) | river | dam, canals and mills: production, food |
| 4 | BUILDING_HZ_UMAYYAD_MOSQUE | Umayyad Mosque | WW Medieval | TECH_MEDIEVAL_LIFESTYLE (45) | Islam + mosque | great mosque of Damascus: culture, happiness (religion) |
| 5 | BUILDING_HZ_LALIBELA_CHURCHES | Rock-Hewn Churches of Lalibela | WW Medieval | TECH_HZ_PILGRIMAGE (48) | Christianity + temple | a New Jerusalem: culture, happiness, pilgrims (religion) |
| 6 | BUILDING_HZ_HUSUNI_KUBWA | Husuni Kubwa | WW Medieval | TECH_HZ_LATEEN_SAIL (46) | coastal | Kilwa's palace-emporium: trade routes, gold |
| 7 | BUILDING_HZ_WALLS_OF_BENIN | Walls of Benin | WW Medieval | TECH_ENGINEERING (46) | - | earthworks: city defence here and in all cities |
| 8 | BUILDING_HZ_SELIMIYE_MOSQUE | Selimiye Mosque | WW Renaissance | TECH_RENAISSANCE_LIFESTYLE (56) | Islam + mosque | Sinan's masterpiece: culture, happiness (religion) |
| 9 | BUILDING_HZ_NAQSH_E_JAHAN | Naqsh-e Jahan Square | WW Renaissance | TECH_MERCANTILISM (61) | - | royal square and bazaar: gold, merchants |
| 10 | BUILDING_HZ_FASIL_GHEBBI | Royal Enclosure of Gondar (was "Fasil Ghebbi": a city name in the core) | WW Renaissance | TECH_DIVINE_RIGHT (59) | - | the emperors' enclosure at Gondar: culture, statesmen, lower upkeep |
| 11 | BUILDING_HZ_MUHAMMAD_ALI_MOSQUE | Mosque of Muhammad Ali | WW Industrial | TECH_INDUSTRIAL_LIFESTYLE (70) | Islam + mosque | alabaster mosque of the Citadel: culture, happiness (religion) |
| 12 | BUILDING_HZ_HEJAZ_RAILWAY | Hejaz Railway | WW Industrial | TECH_RAILROAD (72) | Islam in the city | the pilgrims' railway: +2 trade routes, +50 percent trade yield (review: the empire-wide route was trimmed) |
| 13 | BUILDING_HZ_ASWAN_LOW_DAM | Aswan Low Dam | WW Industrial | TECH_AGRICULTURAL_ENGINEERING (75) | river | storage for irrigation: food, health |
| 14 | BUILDING_HZ_GREAT_MOSQUE_OF_TOUBA | Great Mosque of Touba | WW Atomic | TECH_ATOMIC_LIFESTYLE (85) | Islam + mosque | the Mourides' pilgrimage mosque: culture, happiness (religion) |
| 15 | BUILDING_HZ_AKOSOMBO_DAM | Akosombo Dam | WW Atomic | TECH_ADVANCED_METALLURGY (87) | river | power for an aluminium smelter: power, production |
| 16 | BUILDING_HZ_BOSPHORUS_BRIDGE | Bosphorus Bridge | WW Atomic | TECH_HIGHWAY_SYSTEMS (90) | coastal | Europe to Asia: trade routes, gold |
| 17 | BUILDING_HZ_HASSAN_II_MOSQUE | Hassan II Mosque | WW Information | TECH_INFORMATION_LIFESTYLE (105) | Islam + mosque, coastal | the mosque on the sea: culture, happiness (religion) |
| 18 | BUILDING_HZ_BIBLIOTHECA_ALEXANDRINA | Bibliotheca Alexandrina | WW Information | TECH_DIGITIZATION (112) | - | the new library of Alexandria: research, culture, education |
| 19 | BUILDING_HZ_NOOR_OUARZAZATE | Noor Ouarzazate | WW Information | TECH_HZ_GRID_STORAGE (114) | desert vicinity | solar heat stored in salt: power, production, clean air |
| 20 | BUILDING_HZ_GREAT_MAN_MADE_RIVER | Great Man-Made River | WW Information | TECH_HZ_PRECISION_AGRICULTURE (114) | desert vicinity | fossil water piped to the coast: health, food |
| 21 | BUILDING_HZ_NIZAMIYYA | The Nizamiyya | NW Medieval | TECH_CIVIL_SERVICE (46) | - | madrasas of Nizam al-Mulk: research, education |
| 22 | BUILDING_HZ_BENIN_BRONZE_CASTERS | Guild of Benin Bronze Casters | NW Medieval | TECH_GUILDS (49) | - | royal guild of casters: culture, Great Artists |
| 23 | BUILDING_HZ_TERSANE_I_AMIRE | Tersane-i Amire | NW Medieval (plan era) | TECH_HZ_ARSENAL_PRODUCTION (plan) / fallback TECH_NAVAL_CANNON (59) | coastal | the Imperial Arsenal: ships built faster, naval experience |
| 24 | BUILDING_HZ_DAR_AL_FUNUN | Dar al-Funun | NW Industrial | TECH_HZ_RESEARCH_UNIVERSITIES (71) | - | Iran's first polytechnic: research, Scientists, Engineers |

Spread (World Wonders): Classical 3, Medieval 4, Renaissance 3, Industrial 3, Atomic 3, Information 4. Religion-themed
after the Renaissance (census: none): 11, 12, 14, 17 (FLAVOR_RELIGION highest).

## 2. Name search (what was searched)

`python tools\names_r11.py --mine PA` on all 24 names: all free (near misses only: "Pyramids" (an unloaded zWIP
improvement), "Walls", the Horizons civilization "Benin").

`_work\wwsearch_pa.py` (every building's display name AND pedia text, 7,188 buildings) - searched and what it found:

- ALREADY IN THE GAME (dropped): Great Zimbabwe (core, live 35), Great Mosque of Djenne (core), University of
  Sankore (Timbuktu), House of Wisdom (Baghdad), Mansuri Bimaristan (round 7), Spiral Minaret (Samarra), Petra, Apadana
  Palace and Persepolis Fortification Archive, Topkapi Palace, Blue Mosque, Hagia Sophia, Krak des Chevaliers, Alamut,
  Qanat of Gonabad, Windmills of Nashtifan, Damascus Steel Forges, Book of Optics, Abu Simbel, Great Library, Great
  Lighthouse, Sultan Han, Cyrus Cylinder, Tomb of Cyrus, Behistun, Ishtar Gate, Suez Canal, Azadi Tower, Burj
  Khalifa, Burj Al-Arab, Kingdom Centre, Palm Islands, Masdar City, King Abdullah Economic City, Jeddah Tower,
  Dubai World Central, Khazar Islands, Groote Schuur Hospital, Great Green Wall, Sultan Qaboos Grand Mosque, Gombe
  Stream Research Centre, Shrine of Bab (Baha'i religion building).
- FREE (searched name + other names): Meroe / Meroitic / Kandake / Napata / Nubian pyramids; Aksum / Axum / Ezana /
  obelisk; Shushtar / Band-e Kaisar; Umayyad / Great Mosque of Damascus; Lalibela / Bete Giyorgis / St George /
  rock-hewn; Kilwa / Husuni; Benin walls / Iya / moat; Selimiye / Selim II / Edirne / Sinan; Isfahan / Naqsh / Imam
  Square / Maidan / Shah Abbas; Gondar / Fasil / Fasilides / Royal Enclosure; Muhammad Ali / Alabaster / Citadel of
  Cairo; Hejaz / Hijaz; Aswan / Low Dam / Old Aswan; Touba / Mouride / Amadou Bamba; Akosombo / Volta; Bosphorus /
  Golden Horn; Hassan II / Casablanca; Bibliotheca / Alexandrina / Library of Alexandria (only the ancient Great
  Library); Noor / Ouarzazate; Man-Made River / Kufra / aquifer; Nizamiyya / Nizam; Benin bronze casters / Oba;
  Tersane / Arsenal (only the Venetian Arsenal and others in Europe); Dar al-Funun / Amir Kabir; also free: Kariba,
  Mapungubwe, Kano, Swahili coast (culture buildings only), Taq Kasra / Ctesiphon, Al-Azhar, Qarawiyyin, Kairouan
  (pedia mention only), Dome of the Rock, Maragheh, Egyptian Museum, Uganda Railway, Makerere / Fourah Bay / Ibadan,
  Yamoussoukro, Grand Ethiopian Renaissance Dam.
- Left out on purpose: Maragheh Observatory (the RZ thread's draft technology Naked-Eye Observatories names it - the
  thread will want it); Carthage's cothon (the RO thread's Artificial Harbors); Dome of the Rock (kept the less
  contested Umayyad Mosque of the same decades).

## 3. Decisions and doubts

- **Technologies.** 22 items sit on LIVE technologies of live column 34-114 (cut-off 24). Two have a round-11 true
  home with a live fallback in the generator (`home` / `tech`): Pyramids of Meroe -> `TECH_HZ_MAUSOLEA` (the RT
  thread's Mausolea; fallback `TECH_CLASSICAL_LIFESTYLE`), Tersane-i Amire -> `TECH_HZ_ARSENAL_PRODUCTION` (the RG
  thread's Arsenal Production; fallback `TECH_NAVAL_CANNON`). Both are ALREADY in `TECH_PLAN_R11.tsv` (47 round-11
  rows on 2026-11-28), so the generator uses the homes now and prices them by the plan's `cost_col` (40 and 49).
  If the plan drops either, the next run falls back and prints `FALLBACK:`.
- **Gate columns.** Four wonders sit on era gateways that the census shows empty (Medieval 45, Renaissance 56,
  Industrial 70, Atomic 85, Information 105 hold 0-1 buildings): Umayyad Mosque (705-715, the start of the medieval
  caliphate), Selimiye (1568-75), Mosque of Muhammad Ali (begun c. 1830, the moderniser of Egypt), Great Mosque of
  Touba (1930s-1963), Hassan II Mosque (1986-93). A reviewer who prefers thematic homes could move them; the
  Selimiye's best alternative would be `TECH_HUMANISM`.
- **Religion.** Mosques copy the live pattern of the Blue Mosque / Sultan Qaboos Grand Mosque: `ReligionType` +
  `PrereqReligion` Islam + an Islamic Mosque in the city, `iStateReligionHappiness` 1. Lalibela the same with
  Christianity and a Christian Temple. The Hejaz Railway needs only Islam in the city (`PrereqReligion`). The
  rebalance model does not value `iStateReligionHappiness` (it is a bonus on top of the median).
- **Values.** Every World Wonder is at or above its era's core median per 1,000 hammers (model of
  `tools\wonder_rebalance.py`, printed by the generator, enforced by the verifier). Highest ratios: Hejaz Railway
  (an empire-wide +1 trade route, as the core Sultan Qaboos Grand Mosque) and Naqsh-e Jahan; the National Wonders
  are cheap by the house rule (x2) and so have high ratios - no rule caps them.
- **Renamed.** "Fasil Ghebbi" is a core CITY name (`TXT_KEY_CITY_NAME_FASIL_GHEBBI`): the wonder is called "Royal
  Enclosure of Gondar" (Type kept). Tool gap: `names_r11.py` does not know city names; the validator caught it.
- **Overlap risk with threads.** RT (Mausolea) could also want Meroe; RG (Arsenal Production) an arsenal; RZ (Naked-Eye
  Observatories) Maragheh, which this batch left out on purpose. The names tool will catch exact clashes once the
  threads stage.
- **Not done here**: no art (requests in `art_PA.tsv`: 24 icons + 24 splashes); no re-homes; no core patches.

## 4. Sources (one line per Type; second sources and corrections in `_work\factcheck_PA.md`)

- `BUILDING_HZ_PYRAMIDS_OF_MEROE` - UNESCO World Heritage List 1336 "Archaeological Sites of the Island of Meroe"
  (2011); Wikipedia "Pyramids of Meroe" and "Giuseppe Ferlini" (Ferlini 1834, the pyramid of Amanishakheto);
  National Geographic, "Nubian pyramids of Meroe" (2016).
- `BUILDING_HZ_STELAE_OF_AKSUM` - UNESCO news 456 / 458 and document 102655 (Stele 2 returned 2005, re-erected and
  unveiled 4 September 2008, 24 m, 150 t); UNESCO World Heritage List 15 "Aksum" (1980); Wikipedia "Obelisk of Axum";
  S. Munro-Hay, Aksum: An African Civilisation of Late Antiquity (1991) for coinage and the fallen great stele.
- `BUILDING_HZ_WATERWORKS_OF_SHUSHTAR` - UNESCO World Heritage List 1315 "Shushtar Historical Hydraulic System"
  (2009) and its nomination file; Wikipedia "Band-e Kaisar" (Valerian tradition, Shapur I, 260).
- `BUILDING_HZ_UMAYYAD_MOSQUE` - Britannica "Great Mosque of Damascus"; K. A. C. Creswell, Early Muslim Architecture
  (begun 705 by al-Walid I, finished c. 715; mosaics; the shrine of John the Baptist / Yahya).
- `BUILDING_HZ_LALIBELA_CHURCHES` - UNESCO World Heritage List 18 "Rock-Hewn Churches, Lalibela" (1978); Britannica
  "Lalibela" (Zagwe king, late 12th - early 13th century, the "new Jerusalem", Bete Giyorgis).
- `BUILDING_HZ_HUSUNI_KUBWA` - Archnet site 3780 "Husuni Kubwa" (octagonal pool, 8 m); Archaeology magazine "The
  Sultan's African Palace" (al-Hasan ibn Sulaiman, unfinished); National Geographic History 2020 (Chittick's
  excavation); Ibn Battuta, Rihla, tr. H. A. R. Gibb ("Kilwa is one of the most beautiful and well-constructed towns
  in the world"); UNESCO World Heritage List 144 (1981).
- `BUILDING_HZ_WALLS_OF_BENIN` - Wikipedia "Benin Moat" (c. 800 - c. 1460, Guinness 1974); Metropolitan Museum of
  Art, "Benin City Earthworks and Urban Planning" (inner and outer rings, losses to modern building); P. J. Darling,
  African Archaeology (survey of the earthworks).
- `BUILDING_HZ_SELIMIYE_MOSQUE` - UNESCO World Heritage List 1366 "Selimiye Mosque and its Social Complex" (2011);
  G. Necipoglu, The Age of Sinan (2005) (1568-1575; Sinan's own grading in the Tezkiret ul-Bunyan).
- `BUILDING_HZ_NAQSH_E_JAHAN` - UNESCO World Heritage List 115 "Meidan Emam, Esfahan" (1979); Britannica "Isfahan"
  (capital from 1598; the square 510 x 165 m in Britannica, 560 x 160 m in Wikipedia - the text says "more than 500 by about 160"; "Isfahan is half the world").
- `BUILDING_HZ_FASIL_GHEBBI` - UNESCO World Heritage List 19 "Fasil Ghebbi, Gondar Region" (1979: 900-metre wall,
  Fasilides 1632-1667, capital from 1636); Britannica "Gondar".
- `BUILDING_HZ_MUHAMMAD_ALI_MOSQUE` - Egyptian Ministry of Tourism and Antiquities, egymonuments.gov.eg "Muhammad Ali
  Mosque" (clock tower from Louis-Philippe, 1845); Mosqpedia 343 (1830-1848, Yusuf Bushnak); Wikipedia "Cairo
  Citadel Clock" (arrived 1846, installed 1855-56).
- `BUILDING_HZ_HEJAZ_RAILWAY` - Britannica 1911 "Hejaz Railway" (Abdulhamid's appeal, May 1900); AramcoWorld 2026
  "Ottoman-era Hijaz Railway"; Wikipedia "Hejaz railway" (Damascus-Medina c. 1,300 km, reached Medina 1908, Arab
  Revolt raids).
- `BUILDING_HZ_ASWAN_LOW_DAM` - Grace's Guide "Aswan Low Dam"; Wikipedia "Aswan Low Dam" (1898-1902, opened 10
  December 1902, Willcocks, raised 1907-12 and 1929-33, 1,950 m).
- `BUILDING_HZ_GREAT_MOSQUE_OF_TOUBA` - Structurae "Touba Great Mosque" (works 1931 - 7 June 1963, minaret c. 87 m);
  Wikipedia "Touba" and "Amadou Bamba" (founded 1887, exile 1895, died 1927, Grand Magal); Boston University African
  Studies Center note on Touba.
- `BUILDING_HZ_AKOSOMBO_DAM` - Britannica "Akosombo Dam" (begun 1961, completed 1965); Institution of Civil Engineers
  "Akosombo Dam"; Wikipedia "Lake Volta" (8,502 square kilometres, largest reservoir by surface area); Daedalus 2021
  (Miescher) on the Volta River Project and resettlement.
- `BUILDING_HZ_BOSPHORUS_BRIDGE` - Britannica "Bosporus I Bridge" (main span 1,074 m); Structurae; AramcoWorld
  Sept/Oct 1973 "Bridge across the Bosporus"; Wikipedia "Bosphorus Bridge" (opened 30 October 1973, fourth-longest
  span, renamed 2016).
- `BUILDING_HZ_HASSAN_II_MOSQUE` - Wikipedia "Hassan II Mosque" and "Michel Pinseau" (1986-1993, minaret 210 m, second
  tallest after Djamaa el Djazair, 2019); MIT Dome / Aga Khan Archnet record (prayer hall and courtyard capacity).
- `BUILDING_HZ_BIBLIOTHECA_ALEXANDRINA` - Britannica "Bibliotheca Alexandrina"; Wikipedia "Bibliotheca Alexandrina"
  (inaugurated 16 October 2002, construction from 1995, 160 m tilted disc, Aswan granite wall, eight million books,
  Internet Archive copy); ICE "Bibliotheca Alexandrina".
- `BUILDING_HZ_NOOR_OUARZAZATE` - NREL SolarPACES project pages "NOOR I", "NOOR III" (160 MW trough with 3 h storage;
  150 MW tower, 247-250 m, 7 h storage); Wikipedia "Ouarzazate Solar Power Station" (four stages, 580 MW, c. 3,000 ha).
- `BUILDING_HZ_GREAT_MAN_MADE_RIVER` - Britannica "Great Man-Made River" (phase I celebrated at Benghazi 1991);
  Wikipedia "Great Man-Made River" (water found 1953 in oil exploration, work from 1984, 4 m pipes, more than 1,300
  wells); Guinness World Records "Largest irrigation project".
- `BUILDING_HZ_NIZAMIYYA` - Wikipedia "Nizamiyya" and "Al-Nizamiyya of Baghdad" (founded 1065, opened 1067; al-Ghazali
  appointed July 1091); Encyclopaedia Iranica "Nezamiya"; Britannica "Nizam al-Mulk" (1018-1092, murdered October 1092).
- `BUILDING_HZ_BENIN_BRONZE_CASTERS` - Metropolitan Museum of Art "Bronze Casters of Igun Street"; Smarthistory "Igun
  Eronmwon (brass-casters' guild)"; Wikipedia "Igun Street" and "Benin Bronzes" (1897; returns from 2022).
- `BUILDING_HZ_TERSANE_I_AMIRE` - Wikipedia "Imperial Arsenal" (founded after 1453, enlarged under Selim I 1512-1520,
  nearly 100 ships at once); C. Imber, "The Reconstruction of the Ottoman Fleet after the Battle of Lepanto,
  1571-1572"; B. Ari and M. Zan (2022), "Six months to rebuild the Ottoman fleet after the defeat at Lepanto".
- `BUILDING_HZ_DAR_AL_FUNUN` - Encyclopaedia Iranica "Dar al-Fonun"; University of Tehran history page (opened 13
  days before Amir Kabir's death); Smithsonian archives note (first seven teachers Austrian).

## 5. What was made

`_work\table_pa.md` (generated: Type, technology, live / cost column, cost, value per 1,000 hammers against the era
target, effect).

## 6. Review (r11-rev-w1, 2026-11-28)

`_work\review_PA.md` holds the review: the Hejaz Railway's trade route in every city made local (no live
Industrial World Wonder does the same), Naqsh-e Jahan trimmed (1.72 -> 1.58 x the era median), the 17 REVIEW facts
re-checked against fetched pages (`content\r11\research\factfetch\fetch_045_a34a790c4f.md`,
`fetch_058_a9b5b89e67.md`) and the texts rewritten where a page disagreed or was silent. Precedent for the Walls of
Benin's defence in every city: the core Seti Pir (Medieval, TECH_FEUDALISM, +15 percent in all cities).
