# Batch ZR - round 14 "Cavalcade", Part III, plan rows W3 (Industrial World Wonders)

Author r14-wonder-a, 2026-12-05. Generator `_work\gen_zr.py` (the table) + `_work\wlib_r14w.py` (writer and
checks, identical to ZP's). Files: `Modules\Horizons\Horizons_ZR_CIV4BuildingInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_ZR_CIV4GameText.xml`, `_work\art_ZR.tsv`, `_work\table_zr.md`.

## What was made (from `_work\table_zr.md`; Industrial median 5.63 per 1,000)

| name | Type | technology (live col / cost col) | iCost | value / 1000 (ratio) | effect |
|---|---|---|---|---|---|
| Hawa Mahal | BUILDING_HZ_HAWA_MAHAL | TECH_ROMANTICISM (79 / 62) | 3780 | 6.51 (1.16) | culture 8, +2 happy, +2 health, Great Artist 1, many visitors |
| Library of Congress | BUILDING_HZ_LIBRARY_OF_CONGRESS | TECH_HZ_RESEARCH_UNIVERSITIES (79 / 62) | 3780 | 6.12 (1.09) | free Library in every city, research 8 +10 percent, culture 4, Great Scientist 2, education |
| The Great Wave off Kanagawa | BUILDING_HZ_GREAT_WAVE | TECH_IMPRESSIONISM (85 / 68) | 4800 | 5.85 (1.04) | culture 12 +10 percent, gold 2, +1 happy, +50 percent foreign trade yield, Great Artist 3, visitors |
| Eastern State Penitentiary | BUILDING_HZ_EASTERN_STATE_PENITENTIARY | TECH_CRIMINOLOGY (85 / 68) | 4800 | 6.50 (1.15) | crime -60 a turn, production 3, 2 Warden slots, +25 espionage defence, Great Detective 3 |
| Darjeeling Himalayan Railway | BUILDING_HZ_DARJEELING_RAILWAY | TECH_HZ_PACKAGE_TOURS (89 / 70) | 5220 | 6.17 (1.10) | gold 8, culture 4, +1 happy, +1 health, +1 trade route, +25 percent trade yield, Great Merchant 2, tourism 20; hills nearby |
| On the Origin of Species | BUILDING_HZ_ORIGIN_OF_SPECIES | TECH_HZ_NATURAL_SELECTION (94 / 70) | 5220 | 6.04 (1.07) | research 10 +15 percent, culture 4, +1 health, Great Scientist 3, education |
| Lick Observatory | BUILDING_HZ_LICK_OBSERVATORY | TECH_HZ_ASTROPHOTOGRAPHY (93 / 70) | 5220 | 5.87 (1.04) | research 12 +15 percent, 2 Scientist slots, Great Scientist 3, education; hills or peaks nearby |

Names claimed for ZR (`names_r14.py --mine ZR`); `--batch ZR`: 0 clashes. All techs live, enabled, not bGlobal,
columns 79-94, one wonder per tech.

## Checks (last runs)
- `python gen_zr.py` -> `ZR: 0 fault(s)`.
- `validate_r14.py staging\ZR` -> `ERRORS: 0  WARNINGS: 0`.
- `cost_r14.py check staging\ZR` -> 7 ok, 0 PRICE / WEAK.

## Plan rows (W3) and decisions
- All 7 main rows written; reserve Palais Garnier not needed (no W3 row in `plan\wonders_taken_by_threads.tsv`,
  52 rows at the last run; the plan notes guessed Darjeeling / Origin / Eastern State might go to threads - they
  did not).
- Empire-wide effect: only the Library of Congress `FreeBuilding` BUILDING_LIBRARY (live, no ObsoleteTech).
  Live Industrial precedents of a free building in every city: Sydney Opera House (Opera House, TECH_REALISM,
  col 84), Bolshoi (Theatre, col 84), Eiffel Tower (Broadcast Tower, col 88), Ellis Island (col 79); Renaissance
  Smithsonian (Museum, col 67). The value model counts FreeBuilding as 0, so the ratio 1.09 understates it.
- Lick Observatory: the plan's "free observatory building in the city" would be FreeBuilding = every city; not
  taken (no need for a second empire-wide grant in one batch). Gate: hills or peaks in the vicinity
  (`PrereqOrTerrain`, form of PA). Darjeeling: hills in the vicinity; the plan's "movement in hills" has no
  building tag.
- Eastern State: the plan's "unhappiness from the prison" not taken (the model would push the rest up to cover
  it); crime -60 sits between live Scotland Yard (-33) and Alcatraz (-75) on the same tech. Great Detective
  points as live 221B Baker Street. Note: a live building BUILDING_PANOPTICON_PRISON (radial surveillance) exists;
  different item.
- Hawa Mahal: the plan's "health or happiness in hot cities" made unconditional (+2 health, +2 happy); no
  climate gate (Jaipur's heat is not a terrain tag).
- The Great Wave: Japonisme as foreign trade yield (+50 percent) and culture; tech home Impressionism (the plan's;
  the page says Hokusai's art inspired the Impressionists).

## Sources (fetched 2026-12-05, Wikipedia API plain-text extract of the whole article)
| wonder | page | facts used |
|---|---|---|
| Hawa Mahal | https://en.wikipedia.org/wiki/Hawa_Mahal | edge of City Palace, zenana, 1799, Sawai Pratap Singh grandson of Jai Singh, Khetri Mahal, Lal Chand Ustad, five storeys, ~15 m, red and pink sandstone, 953 jharokhas, lattice for royal women, breeze cooling, street face is the back, 2006 renovation after 50 years |
| Library of Congress | https://en.wikipedia.org/wiki/Library_of_Congress | 24 April 1800 act signed by Adams, 5,000 dollars, Capitol 1800, burned August 1814, Jefferson's offer, January 1815, 6,487 books, broad subjects, fire 24 Dec 1851 two-thirds, 1870 copyright deposit (two copies), building 1890-1897 (Thomas Jefferson Building), de facto national library, ~173 million items, 470+ languages |
| The Great Wave | https://en.wikipedia.org/wiki/The_Great_Wave_off_Kanagawa | Hokusai 1760-1849, late 1831, first of Thirty-six Views of Mount Fuji, oshiokuri-bune fish barges for Edo Bay, claws of foam, Prussian blue from Holland from 1820, Japanese + European perspective, ~100 surviving, 19th-century collections, Monet / van Gogh / Debussy, "possibly the most reproduced image" |
| Eastern State | https://en.wikipedia.org/wiki/Eastern_State_Penitentiary | opened 25 Oct 1829, John Haviland, seven corridors, heated skylit cells, 500 in isolation, hub / wagon wheel, Pennsylvania (separate) system from Walnut Street Jail, reform, warden daily visit law, largest and most expensive US public structure, model for 300+ prisons, Dickens and Tocqueville visited, solitary ended by 1913, operational until 1971, National Historic Landmark |
| Darjeeling railway | https://en.wikipedia.org/wiki/Darjeeling_Himalayan_Railway | Prestage of the Eastern Bengal Railway, Siliguri, accepted 1879, built 1879-1881, 610 mm, ~88 km, ~100 m to ~2,200 m, zig-zags and loops, Ghum 2,260 m highest station in India, tea stored for Kolkata (Jorebungalow), B-class 1889-1925 British-built, daily tourist trains, UNESCO 5 Dec 1999 |
| Origin of Species | https://en.wikipedia.org/wiki/On_the_Origin_of_Species | "big book", Beagle 1830s, Wallace parcel 18 June 1858 (Maluku), Linnean Society 1 July 1858 little reaction, "abstract", John Murray, 24 Nov 1859, fifteen shillings, 1,250 copies taken up on 22 Nov, common descent / branching pattern, sixth edition 1872, foundation of evolutionary biology |
| Lick Observatory | https://en.wikipedia.org/wiki/Lick_Observatory | James Lick carpenter and piano maker, 700,000 dollar bequest, Mount Hamilton east of San Jose, county road for wagons, built 1876-1887, buried 1887 under the telescope site, 36-inch Clark lens, first light 3 Jan 1888, largest refractor until 1897 (Yerkes), University of California May 1888, first permanently occupied mountain-top observatory, Barnard's photographs, Amalthea 1892 |

## Doubts for the coordinator
- Library of Congress and On the Origin of Species are a living institution and a book; decision 9 allows
  museums and "campaigns rather than places" as World Wonder buildings - the same reading is taken here.
- Origin of Species sits on TECH_HZ_NATURAL_SELECTION at column 94 (Industrial). Live core content about Darwin
  is an event (`EVENTTRIGGER_DARWINS_VOYAGE`) and a great-person name, not a building: no clash.
