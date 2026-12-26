# Batch PG - wonders of the Americas and Oceania (round 11 "Grandeur")

Author `r11-pg`, 2026-11-28. Generator `_work\gen_pg.py` (ONE table: names, numbers, texts, art); checker
`_work\verify_pg.py`; fact check `_work\factcheck_PG.md`. Binding: `content\r11\AUTHOR_BRIEF_R11.md`,
`ROUND11_GUIDE.md` 1-3 and 5, `PRIMER_R11.md` 4.2 / 4.3, `DECISIONS_R11.md` (cut-off column 24).

Files: `Modules\Horizons\Horizons_PG_CIV4BuildingInfos.xml` (24 BuildingInfo), `XML\GameText\Modules\Horizons\
Horizons_PG_CIV4GameText.xml` (72 keys), `art_PG.tsv` (48 rows: icon + splash each), `_work\table_pg.md`.

## 1. The list

20 World Wonders + 4 National Wonders, all `MAPCATEGORY_EARTH`. Every main technology is at live column 37 or later
(Classical era or later). One item names a round-11 technology as its true home: the Great Law of Peace (Type HAUDENOSAUNEE_GRAND_COUNCIL)
on `TECH_HZ_THING_ASSEMBLIES` (thread RF; in `TECH_PLAN_R11.tsv` since 05:01 at x_new 48, cost_col 42). The
generator uses a round-11 tech only while the plan has it, else the live fallback `TECH_PARLIAMENTS` (live 53), and
prints `FALLBACK:` when it does.

| # | Type | name | class | technology (live col) | era | gate | the one clear effect |
|---|---|---|---|---|---|---|---|
| 1 | BUILDING_HZ_MONTE_ALBAN | Monte Alban | WW | TECH_CITY_PLANNING (37) | Classical | hills near | a mountaintop capital: culture, lower maintenance, Great Statesman |
| 2 | BUILDING_HZ_NEWARK_EARTHWORKS | Newark Earthworks | WW | TECH_CALENDAR (37) | Classical | - | a lunar observatory of earth: research, culture, Great Scientist |
| 3 | BUILDING_HZ_PUQUIOS_OF_NASCA | Puquios of Nasca | WW | TECH_HZ_QANATS (38) | Classical | desert near | water under the desert: health and food |
| 4 | BUILDING_HZ_NAN_MADOL | Nan Madol | WW | TECH_ENGINEERING (46) | Medieval | coastal | the basalt islets: production, culture, defence |
| 5 | BUILDING_HZ_PUEBLO_BONITO | Great House of Pueblo Bonito | WW | TECH_ARCHITECTURE (48) | Medieval | - | the great house on the Chaco roads: +2 trade routes, culture |
| 6 | BUILDING_HZ_CHAN_CHAN | Palaces of Chan Chan | WW | TECH_GUILDS (49) | Medieval | - | the city of crafts: gold, production, artisans |
| 7 | BUILDING_HZ_GUARANI_MISSIONS | Jesuit Missions of the Guarani | WW | TECH_HZ_REFORMATION (60) | Renaissance | - | missions and their music: religion field, culture, Great Prophet |
| 8 | BUILDING_HZ_ERIE_CANAL | Erie Canal | WW | TECH_HZ_CANAL_LOCKS (62) | Renaissance | river | the canal that opened the interior: trade routes, gold |
| 9 | BUILDING_HZ_CITADELLE_LAFERRIERE | Citadelle Laferriere | WW | TECH_NATIONALISM (67) | Renaissance | hills or peaks near | fortress of independence: defence, experience |
| 10 | BUILDING_HZ_CENTRAL_ANDEAN_RAILWAY | Central Andean Railway | WW | TECH_RAILROAD (72) | Industrial | peaks near | a railway over the Andes: production, trade route |
| 11 | BUILDING_HZ_GOLDFIELDS_PIPELINE | Goldfields Water Supply Scheme | WW | TECH_MODERN_SANITATION (75) | Industrial | - | water for the desert goldfields: health, food, gold |
| 12 | BUILDING_HZ_LAS_LAJAS_SANCTUARY | Las Lajas Sanctuary | WW | TECH_CIVIL_ENGINEERING (77) | Industrial | - | a church on a bridge: religion field, happiness, pilgrims |
| 13 | BUILDING_HZ_BRASILIA_CATHEDRAL | Cathedral of Brasilia | WW | TECH_MODERN_ART (89) | Atomic | - | a modernist cathedral: religion field, culture, visitors |
| 14 | BUILDING_HZ_SNOWY_MOUNTAINS_SCHEME | Snowy Mountains Scheme | WW | TECH_GLOBALIZATION (92) | Atomic | river | power and irrigation built by migrants: power, food, production |
| 15 | BUILDING_HZ_VOSTOK_STATION | Vostok Station | WW | TECH_LONG_RANGE_FORECASTING (98) | Atomic | ice near | the ice-core record of climate: research, Great Scientist |
| 16 | BUILDING_HZ_ROTHKO_CHAPEL | Rothko Chapel | WW | TECH_INFORMATION_LIFESTYLE (105) | Information | - | an interfaith chapel: religion field, happiness, culture, less crime |
| 17 | BUILDING_HZ_POTATO_PARK | Potato Park | WW | TECH_HZ_CONSERVATION_BIOLOGY (107) | Information | Potatoes | a living gene bank: food, health |
| 18 | BUILDING_HZ_ITAIPU_DAM | Itaipu Dam | WW | TECH_RENEWABLE_ENERGY (108) | Information | river | clean power on a vast scale: power, production |
| 19 | BUILDING_HZ_ALMA_OBSERVATORY | Atacama Large Millimeter Array | WW | TECH_EXOPLANET_DISCOVERY (108) | Information | desert near | a telescope of 66 antennas: research, Great Scientist |
| 20 | BUILDING_HZ_GUIANA_SPACE_CENTRE | Guiana Space Centre | WW | TECH_COMMERCIAL_SPACEFLIGHT (115) | Information | coastal | an equatorial launch site: production, research, gold |
| 21 | BUILDING_HZ_HAUDENOSAUNEE_GRAND_COUNCIL | Great Law of Peace (reviewer's rename: the Grand Council is a living body) | NW | TECH_HZ_THING_ASSEMBLIES (plan x48; fallback TECH_PARLIAMENTS 53) | Medieval | - | the Great Law of Peace: happiness, less war weariness, Great Statesman |
| 22 | BUILDING_HZ_PUUHONUA_O_HONAUNAU | Pu'uhonua o Honaunau | NW | TECH_JURISPRUDENCE (59) | Renaissance | coastal | the place of refuge: less crime, health, happiness |
| 23 | BUILDING_HZ_BOTANICAL_EXPEDITION | Royal Botanical Expedition | NW | TECH_BOTANY (66) | Renaissance | - | the flora of New Granada: research, health, Great Scientist |
| 24 | BUILDING_HZ_AERIAL_MEDICAL_SERVICE | Aerial Medical Service | NW | TECH_AVIATION (88) | Atomic | - | the flying doctor: +1 health in every city, Doctors |

Counts: World Wonders Classical 3, Medieval 3, Renaissance 3, Industrial 3, Atomic 3, Information 5 (columns 105-115:
the census' thin block 111-120 gets Guiana at 115). National Wonders Medieval 1, Renaissance 2, Atomic 1. Regions:
North America 5 (Newark, Pueblo Bonito, Erie, Rothko, Haudenosaunee), Mesoamerica 1 (Monte Alban), Caribbean 1
(Citadelle), Andes 5 (Puquios, Chan Chan, railway, Potato Park, ALMA), rest of South America 6 (Guarani missions,
Las Lajas, Botanical Expedition, Brasilia, Itaipu, Guiana), Oceania 5 (Nan Madol, Pu'uhonua, Goldfields, Snowy,
Aerial Medical Service), Antarctica 1 (Vostok). CENSUS gaps filled: religion-field World Wonders after the
Renaissance (none today) - Las Lajas (Industrial), Brasilia (Atomic), Rothko (Information); growth and
happiness/health in the Information era (Potato Park, Rothko); a building on the empty gateway column 105.

Renamed after the validator (exact clash with core city names `TXT_KEY_CITY_NAME_CHAN_CHAN` and
`TXT_KEY_CITY_NAME_PUEBLO_BONITO`): "Chan Chan" -> "Palaces of Chan Chan", "Pueblo Bonito" -> "Great House of
Pueblo Bonito" (the validator flagged only Chan Chan; Pueblo Bonito is the same case, renamed to be safe).

## 2. Name search (python tools\names_r11.py --mine PG ..., 2026-11-28)

All 24 display names are FREE (`names_r11.py --batch PG`: 0 clashes). Also searched (free unless noted): La Danta,
El Mirador, Temple of the Inscriptions, Great Pyramid of Cholula, Huaca del Sol, Hieroglyphic Stairway, Hohokam
Canals, Bonampak, Pulemelei Mound, Kuelap, Pyramid of the Niches, Dike of Nezahualcoyotl, Sacsayhuaman, Tembleque
Aqueduct, Guarani Missions, Templo Mayor, Chinampas (near: core building Chinampa), Tipon, Qeswachaka, San Felipe de
Barajas, ALMA, Great Tree of Peace, Flying Doctor Service; "Montreal Protocol" CLASHES (PROJECT_HZ_MONTREAL_PROTOCOL,
batch JA) - dropped.

Other names of each subject searched in EVERY game text (core + all modules, a one-pass scan of every GameText
file; script `scratchpad\pg\textgrep.py`): Monte Alb(an), Newark, Puquio, Nan Madol / Pohnpei (only the Micronesian
culture pedia and the Isokelekel unit), Pueblo Bonito / Chaco (city names only), Chan Chan (Chimu culture pedia,
city name), Guarani, Erie Canal (one line in the Navvies unit pedia), Laferri(ere) (Haiti civilization pedia),
Ferrocarril, Goldfields / Coolgardie / Kalgoorlie (city name), Las Lajas, Brasilia, Snowy Mountains, Vostok (only
rockets / Vladivostok), Rothko, Potato Park, Itaipu (city name), Atacama (pedias of the VLT / ELT - other
telescopes), Kourou / Guiana Space, Haudenosaunee / Great Law (Iroquois civilization, leaders, Federalism civic),
Honaunau / heiau, Mutis, Flying Doctor, Hohokam, Kuelap, Tajin, Templo Mayor. No existing building, project or wonder
has any of these subjects.

Already in the game and therefore NOT taken (checked by name and text): Machu Picchu, Chichen Itza, Cahokia Mounds,
Mesa Verde, Serpent Mound, Pyramids of the Sun and Moon, Pyramid of the Magician, Temple of Ah Cacao (Tikal), Great
Ball Court, Tlaloc's Altar, Nazca Lines, Paracas Mantles, Gate of the Sun, Thirteen Towers of Chankillo, Qhapaq Nan,
Mint of Potosi, Valenciana Mine, Moai Statues, Taputapuatea (a marae), Ha'amonga 'a Maui, Hokule'a, Baiame's
Ngunnhu, Statue of Liberty, Golden Gate, Brooklyn Bridge, Panama Canal, Hoover Dam, Golden Spike, Sydney Opera House,
Cristo Redentor, CN Tower, Arecibo, Mauna Loa Observatory, Mount Wilson, Very Large Telescope, Amundsen-Scott South
Pole Station, Antarctic World Park, Spaceport America, Vehicle Assembly Building, Bell Labs, Kitty Hawk,
Yellowstone, Smithsonian, Independence Hall, Alamo, Ellis Island, Torre Latinoamericana, Montreal Biodome, Biosphere
2, Central Park, Gateway Arch.

Left out on purpose: IceCube and Palomar (thread RZ's scout page names them for its own technologies), Brasilia the
city (thread RY's New Towns), Sacsayhuaman and the Dike of Nezahualcoyotl (room; see section 6).

## 3. Numbers

Prices = house rule at cost_col, read at every run (`_work\table_pg.md` holds the current values): World Wonders
rule_WW 1,404 (Monte Alban) to 14,430 (Guiana); National Wonders rule_NW 600 / 880 / 1,070 / 2,060. Cost ratings as
live Earth wonders (WW 3/1/2/3, `iAsset` 10; NW 1/0/0/1, `iAsset` 6, `bNeverCapture`), `iHurryCostModifier` 100.
Every World Wonder is at or above its era's core median (`verify_pg.py`, model of `tools\wonder_rebalance.py`):
Classical 9.05-9.62 (median 7.97), Medieval 7.24-7.97 (6.71), Renaissance 5.54-6.34 (4.07), Industrial 5.99-6.12
(5.63), Atomic 5.59-6.20 (5.24), Information 3.54-4.53 (3.49). Gates only as core wonders use them:
`PrereqOrTerrain` (hills, peaks, desert), `PrereqOrFeature` ice (as Amundsen-Scott), `bWater` + `iMinAreaSize` 10,
`bRiver`, `Bonus` BONUS_POTATOES (revealed and traded at TECH_GATHERING), `bPower` on the two dams.

## 4. Sources

Searched 2026-11-28 (web search; the pages named). Texts state only what at least one listed source supports;
where sources disagree the text gives the cautious form (see `_work\factcheck_PG.md`).

### Monte Alban
- https://en.wikipedia.org/wiki/Monte_Alban (levelled ridge c. 400 m above the valley, from c. 500 BC; Danzantes; Building J)
- https://www.britannica.com/place/Monte-Alban ; https://lugares.inah.gob.mx/en/node/4351 (INAH; World Heritage 1987)
- Tomb 7 and Alfonso Caso, 1932: Britannica (above)

### Newark Earthworks
- https://www.ohiohistory.org/the-newark-earthworks-and-the-moon/ (Octagon, 18.6-year lunar cycle, Hively and Horn 1982)
- https://www.nps.gov/hocu/learn/news/2023-09-21-world-heritage-inscription.htm ; https://doi.gov/pressreleases/secretary-haaland-applauds-designation-ancient-earthworks-ohio-nations-25th-world (inscribed 19 September 2023, eight sites, Ohio's first)
- https://www.artandobject.com/news/golf-course-ancient-earthworks-now-part-unesco-site (leased to a country club since 1910)

### Puquios of Nasca
- https://en.wikipedia.org/wiki/Puquios (dating disputed, c. AD 500; dozens still working)
- https://atlasobscura.com/places/puquios ; https://explorersweb.com/puquios-the-ancient-aqueducts-of-the-nazca/ (Cantalloc; Lasaponara 2016 wind study)

### Nan Madol
- https://en.wikipedia.org/wiki/Nan_Madol (92 islets, megalithic building from 1180-1200, Saudeleur, Isokelekel c. 1628, World Heritage 2016)
- https://www.metmuseum.org/essays/nan-madol ; https://www.nps.gov/places/nan-madol.htm

### Great House of Pueblo Bonito
- https://www.nps.gov/chcu/learn/historyculture/index.htm (great houses begun mid to late 800s; roads up to 30 feet wide)
- https://www.nps.gov/articles/chaco.htm (D-shaped, four to five storeys, over 600 rooms, 40 kivas, two plazas)
- https://en.wikipedia.org/wiki/Pueblo_Bonito (cacao residue 2009, 1,900 km; macaws; cylinder jars)
- Pueblo and Navajo ancestral place: NPS Chaco pages (above)

### Palaces of Chan Chan
- https://whc.unesco.org/en/list/366 (largest earthen city of pre-Columbian America; inscribed 1986)
- https://en.wikipedia.org/wiki/Chan_Chan ; https://www.britannica.com/place/Chan-Chan (c. 850; Inca conquest c. 1470; ciudadelas; friezes)

### Jesuit Missions of the Guarani
- https://www.Wikipedia.org/wiki/Jesuit_Reduction (30 missions, 141,182 people in 1732; expulsion 1767)
- https://whc.unesco.org/en/list/275 (San Ignacio Mini, Sao Miguel das Missoes etc.; World Heritage)
- https://en.wikipedia.org/wiki/Battle_of_Mboror%C3%A9 (11 March 1641, Guarani victory over the bandeirantes)

### Erie Canal
- https://www.britannica.com/topic/Erie-Canal ; https://www.history.com/this-day-in-history/construction-begins-erie-canal (4 July 1817 at Rome; 26 October 1825; 363 miles; 83 locks)
- https://www.encyclopedia.com/history/encyclopedias-almanacs-transcripts-and-maps/erie-canal-building (cost about 7 million dollars; 100 dollars a ton by road -> about 10)

### Citadelle Laferriere
- https://whc.unesco.org/en/list/180 (National History Park - Citadel, Sans Souci, Ramiers; 1982)
- https://en.wikipedia.org/wiki/Citadelle_Laferri%C3%A8re ; https://www.britannica.com/place/La-Citadelle-Laferriere (1805-1820, Henri Christophe, Bonnet a l'Eveque, c. 900 m)
- https://www.theartnewspaper.com/2026/03/27/haiti-citadelle-laferriere-preservation-comment (cannonballs still stacked)

### Central Andean Railway
- https://en.wikipedia.org/wiki/Ferrocarril_Central_Andino (Meiggs, Malinowski; Galera 4,781-4,783 m)
- https://whc.unesco.org/fr/listesindicatives/6416 (Ticlio / Galera tunnel 1890, La Oroya 1893)
- Oroya fever: https://wwwnc.cdc.gov/eid/article/16/6/09-1937_article (named after the 1870/1871 epidemic among the Oroya line's workers at Cocachacra); https://www.environmentandsociety.org/arcadia/more-human-viewpoint-history-peruvian-disease (Chinese and Chilean workers, 1870)

### Goldfields Water Supply Scheme
- https://www.asce.org/about-civil-engineering/history-and-heritage/historic-landmarks/goldfields-water-supply (566 km; 760 mm steel pipe; eight steam pumping stations; longest freshwater pipeline when built)
- https://www.wa.gov.au/government/media-statements/McGowan-Labor-Government/CY-O%27Connor%27s-Golden-Pipeline-celebrates-120-years-of-service-20230124 (opened 24 January 1903 at Mount Charlotte)
- https://en.wikipedia.org/wiki/Goldfields_Water_Supply_Scheme (O'Connor's death March 1902; Mundaring Weir on the Helena River)

### Las Lajas Sanctuary
- https://en.wikipedia.org/wiki/Sanctuary_of_Las_Lajas (1916-1949; 1802 shrine and first bridge; minor basilica 1954)
- https://globalvoices.org/2016/06/06/the-amazing-stories-of-las-lajas-sanctuary-the-most-beautiful-church-in-the-world/ ; https://miraclehunter.com/marian_apparitions/approved_apparitions/guaitara/index.html (1754, Maria Mueses de Quinones and Rosa)

### Cathedral of Brasilia
- https://en.wikipedia.org/wiki/Cathedral_of_Bras%C3%ADlia (16 columns; cornerstone 12 September 1958; dedicated 31 May 1970; Peretti glass 1990; evangelists, angels)
- https://artsandculture.google.com/story/MgVRXcLqDHwkfg ; https://www.archdaily.com/101516/ad-classics-cathedral-of-brasilia-oscar-niemeyer

### Snowy Mountains Scheme
- https://www.naa.gov.au/students-and-teachers/learning-resources/learning-resource-themes/science-and-technology/construction-and-manufacturing/work-commences-first-blast-snowy-mountain-scheme (17 October 1949, Adaminaby, McKell, Hudson)
- https://en.wikipedia.org/wiki/Snowy_Mountains_Scheme (16 major dams; 225 km of tunnels, pipelines and aqueducts; 1974; 121 deaths)
- https://www.migrationheritage.nsw.gov.au/exhibition/newaustralia/building-the-snowy/ (over 100,000 workers from more than 30 countries)

### Vostok Station
- https://en.wikipedia.org/wiki/Vostok_Station (16 December 1957; minus 89.2 degrees Celsius, July 1983)
- https://sk.sagepub.com/ency/edvol/embed/globalwarming/chpt/vostok-core (1998 core; four glacial cycles, Petit et al. 1999)
- https://www.nature.com/articles/482287a (lake reached 5 February 2012 at about 3,769 m)

### Rothko Chapel
- https://www.rothkochapel.org/assets/pdfs/Fact-Sheet.pdf (the chapel's own fact sheet: opened February 1971; de Menils; 14 paintings)
- https://rothkochapel.org/assets/pdfs/Website_PDF-Broken_Obelisk_and_Grounds.pdf (Broken Obelisk dedicated to Martin Luther King Jr.)
- https://en.wikipedia.org/wiki/Rothko_Chapel (Johnson, Barnstone, Aubry; Rothko died 1970)

### Potato Park
- https://andes.org.pe/potatopark-pisac (ANDES, the communities' partner: about 1,400 native varieties; 9,820 ha)
- https://www.fao.org/plant-treaty/areas-of-work/benefit-sharing-fund/projects/projects-detail/Conservation-and-Sustainable-Use-of-Native-Potato-Diversity-in-the-Potato-Park-Cusco-Peru/en (1,345 varieties, 410 repatriated from the International Potato Center)
- https://ourworld.unu.edu/en/the-thriving-biodiversity-of-peru-potato-park

### Itaipu Dam
- https://en.wikipedia.org/wiki/Itaipu_Dam (treaty 26 April 1973; first unit 5 May 1984; 20 x 700 MW; 103.1 TWh in 2016; Guaira Falls)
- https://ethw.org/Milestones%3AItaipu_Hydroelectric_Power_Plant%2C_1975-1984 (IEEE milestone, 1975-1984)

### Atacama Large Millimeter Array
- https://eso.org/public/news/eso1312/ (inaugurated 13 March 2013, Chajnantor, about 5,000 m)
- https://www.eso.org/public/news/eso1436/ (HL Tauri, 2014, about 450 light-years)
- https://skyandtelescope.org/astronomy-news/alma-observatory-inaugurated/ (66 dishes)

### Guiana Space Centre
- https://www.esa.int/About_Us/50_years_of_ESA/CSG_at_50_half_a_century_of_Europe_s_Spaceport ; https://www.esa.int/ESA_Multimedia/Images/2018/04/Veronique_launch_9_April_1968 (1964 choice; Veronique 9 April 1968)
- https://www.esa.int/About_Us/ESA_history/History_Ariane_L01_1979 (Ariane 1, 24 December 1979)
- James Webb Space Telescope launch on Ariane 5 from Kourou, 25 December 2021: https://www.esa.int/Science_Exploration/Space_Science/Webb

### Great Law of Peace
- https://oneida-nsn.gov/our-ways/great-law-of-peace/ (Oneida Indian Nation, the people's own account: the Peacemaker, Hiawatha, Tadodaho, Tree of Peace, fifty chiefs)
- https://www.nysed.gov/sites/default/files/programs/indigenous-education/unit-the-great-law-of-peace.pdf (curriculum written with Haudenosaunee educators: Jigonsaseh, clan mothers)
- https://en.wikipedia.org/wiki/Great_Law_of_Peace (dating from the 12th to the 15th century; Tuscarora c. 1722)

### Pu'uhonua o Honaunau
- https://www.nps.gov/puho/learn/historyculture/the-great-wall.htm (965 ft wall)
- https://www.nps.gov/puho/learn/historyculture/hale-o-keawe.htm (c. 1650; 23 chiefs)
- https://www.nps.gov/puho/learn/historyculture/puuhonua-o-honaunau.htm (refuge for kapu breakers and defeated warriors; end of the kapu in 1819)

### Royal Botanical Expedition
- https://en.wikipedia.org/wiki/Royal_Botanical_Expedition_to_New_Granada (1783-1816; Mutis; Caldas; drawings in the Real Jardin Botanico, Madrid)
- https://revistas.unal.edu.co/index.php/ensayo/article/view/46328 (the expedition's art, 1783-1816)
- https://en.wikipedia.com/wiki/Mutis (born Cadiz 1732, in New Granada from 1761, died 1808; cinchona)

### Aerial Medical Service
- https://www.naa.gov.au/learn/learning-resources/learning-resource-themes/science-and-technology/transport-and-aviation/first-flying-doctor-trip (17 May 1928, Victory, Welch, Affleck, Julia Creek)
- https://www.flyingdoctor.org.au/news/how-alfred-traeger-gave-outback-its-voice/ (pedal radio)
- https://www.banknotes.rba.gov.au/australias-banknotes/people-on-the-banknotes/reverend-john-flynn (Flynn on the 20-dollar note; mantle of safety)

## 5. Doubts

- The Haudenosaunee Grand Council follows `TECH_HZ_THING_ASSEMBLIES` (plan cell x48, Medieval). If the architect
  moves or drops that technology the generator follows the plan or falls back to TECH_PARLIAMENTS on its own;
  re-run it after each plan change. Its pedia is written from the Oneida Nation's and NYSED's published accounts;
  a Haudenosaunee reader would be the best judge of tone.
- Rothko Chapel stands on the era gateway `TECH_INFORMATION_LIFESTYLE` (column 105, a CENSUS thin spot with no
  building today). If gateways are to stay bare, `TECH_HZ_HYPERTEXT` (107) is not a fit; `TECH_VIRTUAL_SOCIETY`
  (115) is the next best (change `tech` in the table).
- Snowy Mountains Scheme on `TECH_GLOBALIZATION` (92): no live Atomic water/power technology is free in its era
  (Hydroelectricity is Industrial and holds Hoover Dam); the pedia's stress on its 30-nation workforce is the
  link. Itaipu and Snowy each give `bPower`: a second power source in a city is wasted, no harm.
- Values close to the median: Potato Park 3.55, Guiana 3.54 (Information 3.49). Reviewer: Potato Park happiness +2,
  Guiana gold 14 -> 4.18 and 3.77 (review_PG.md).
- Puquios: their date is disputed (Nasca c. AD 500 versus later); the text says so.
- ALMA's name in the game is "Atacama Large Millimeter Array" (the full official name has /submillimeter, used in
  the pedia) - the slash in a display name was avoided.

## 6. For other batches

- Thread RZ (Dome): IceCube Neutrino Observatory (South Pole, completed 2010) fits Multi-Messenger Astronomy; the
  Hale Telescope (Palomar, 1948) fits Sky Surveys - both left to RZ.
- Thread RY (Street): Brasilia (1960) as the New Towns wonder - left to RY; this batch has only its cathedral.
- Thread RN (Net): Hawaiian loko i'a fishponds (Kaloko-Honokohau, Alekoko) for an early aquaculture building.
- Thread RQ (Quest) / LF (Frost): McMurdo Station (1956) and Little America (1929) as Antarctic buildings.
- Wonder ideas not taken for lack of room: Sacsayhuaman (Inca, from the 1440s), the Dike of Nezahualcoyotl (Lake
  Texcoco, 1449), Hohokam canals of the Salt River (c. AD 600-1450), Copan's Hieroglyphic Stairway (AD 755), Pulemelei
  Mound (Samoa), Padre Tembleque Aqueduct (1554-1571), Sudbury Neutrino Observatory (1999), Pierre Auger Observatory
  (2008), Sydney Harbour Bridge (1932), Canadian Pacific Railway (1885), Rideau Canal (1832).
- Projects (JB): the Antarctic Treaty (Washington, 1 December 1959).
