# Round 17 "Mosaic" - the numbers (from the staging mirror, 2026-12-19 22:21)

Counted by `content\r17\tools\counts_r17.py` from the staging mirror `HZ\staging\<B>` (the files the live assembly
gathers; `sync_staging_r17.py check` = 0 differ), the census of `content\r17\research` and the pictures in `HZ\art\prod`.
A World Wonder (WW) is a building with iMaxGlobalInstances 1, a National Wonder (NW) one with iMaxPlayerInstances 1;
B are ordinary buildings. The era of a building is the era of its technology (`PrereqTech`). Round 17 adds no
technology, civic, unit or other kind. After the live install these numbers are to be re-counted from `HZ\final`.

## The census (decision 1, FLOOR = 2)

A building COUNTS for its technology when it is buildable, general (no religion, corporation or civic gate) and
worthwhile (value per 1,000 hammers at or above the 25th percentile of the core buildings of its class and era).
The 35 religion-founding technologies are exempt.

| Era | Technologies | items per tech | with none | with one | thin | new items |
|---|---:|---:|---:|---:|---:|---:|
| Prehistoric | 105 | 3.21 | 10 | 29 | 35 | 42 |
| Ancient | 131 | 3.47 | 23 | 22 | 34 | 46 |
| Classical | 104 | 3.04 | 17 | 11 | 18 | 25 |
| Medieval | 125 | 2.57 | 13 | 18 | 28 | 38 |
| Renaissance | 154 | 2.89 | 5 | 19 | 23 | 27 |
| Industrial | 161 | 3.43 | 8 | 19 | 24 | 29 |
| Atomic | 220 | 3.06 | 10 | 42 | 50 | 58 |
| Information | 135 | 3.04 | 2 | 21 | 22 | 23 |
| Nanotech | 124 | 5.67 | 2 | 4 | 6 | 8 |
| Transhuman | 132 | 5.41 | 4 | 7 | 11 | 15 |
| Stellar | 94 | 6.54 | 3 | 9 | 12 | 15 |
| **All** | 1485 | 3.73 | 97 | 201 | 263 | 326 |

## By kind

| Kind | Number |
|---|---:|
| Technologies that got items (plan rows met) | 263 (263 of 263) |
| Buildings, all | 326 |
| - World Wonders | 63 |
| - National Wonders | 33 |
| - ordinary buildings | 230 |
| - - with production (decision 4.5) | 126 of 230 = 0.55 |
| - - that go obsolete (ObsoleteTech) | 51 |
| Wonders that go obsolete | 0 |
| Buildings with a resource gate | 1 |
| Buildings that need water (coast / river / fresh water) | 23 |
| Buildings that need a terrain or feature | 6 |
| Buildings that need power | 15 |
| Space-only buildings (FS, no MAPCATEGORY_EARTH) | 18 |
| Guide pages (FG, Pedia "Mosaic") / hints | 18 / 12 |
| Files of the unit (module XML + text) | 36 (12 batch folders) |
| Painted pictures | 326 buttons, 96 splashes (all World and National Wonders, decision 16) |
| Movie defines in the shared `Horizons_CIV4ArtDefines_Movie.xml` | 96 |

Plan rows with one item more than `need` (decision 4.1, a true World Wonder): 0.

## By era

| Era | Technologies | World Wonders | National Wonders | Buildings | all | cost (hammers, min-max) |
|---|---:|---:|---:|---:|---:|---|
| Prehistoric | 35 | 10 | 3 | 29 | 42 | 10-552 |
| Ancient | 34 | 11 | 3 | 32 | 46 | 125-1,200 |
| Classical | 18 | 6 | 1 | 18 | 25 | 208-1,620 |
| Medieval | 28 | 7 | 6 | 25 | 38 | 290-2,280 |
| Renaissance | 23 | 5 | 2 | 20 | 27 | 395-3,480 |
| Industrial | 24 | 6 | 2 | 21 | 29 | 605-5,220 |
| Atomic | 50 | 11 | 6 | 41 | 58 | 910-10,110 |
| Information | 22 | 5 | 1 | 17 | 23 | 1,845-17,910 |
| Nanotech | 6 | 0 | 2 | 6 | 8 | 3,105-7,330 |
| Transhuman | 11 | 1 | 5 | 9 | 15 | 5,455-32,730 |
| Stellar | 12 | 1 | 2 | 12 | 15 | 8,755-52,530 |
| **All** | 263 | 63 | 33 | 230 | 326 | |

## By batch

| Batch | Title | Columns | Technologies | Buildings | WW | NW | B | B with production | Buttons | Splashes |
|---|---|---|---:|---:|---:|---:|---:|---|---:|---:|
| FP | Prehistoric | 1-18 | 35 | 42 | 10 | 3 | 29 | 16 (0.55) | 42 | 13 |
| FQ | Ancient I | 21-27 | 16 | 22 | 5 | 3 | 14 | 7 (0.50) | 22 | 8 |
| FH | Ancient II | 28-34 | 18 | 24 | 6 | 0 | 18 | 7 (0.39) | 24 | 6 |
| FL | Classical | 35-45 | 18 | 25 | 6 | 1 | 18 | 8 (0.44) | 25 | 7 |
| FM | Medieval | 48-62 | 28 | 38 | 7 | 6 | 25 | 14 (0.56) | 38 | 13 |
| FR | Renaissance | 63-78 | 23 | 27 | 5 | 2 | 20 | 9 (0.45) | 27 | 7 |
| FI | Industrial | 81-99 | 24 | 29 | 6 | 2 | 21 | 14 (0.67) | 29 | 8 |
| FT | Atomic I | 100-109 | 22 | 28 | 7 | 1 | 20 | 12 (0.60) | 28 | 8 |
| FU | Atomic II | 110-126 | 28 | 30 | 4 | 5 | 21 | 9 (0.43) | 30 | 9 |
| FO | Information | 129-144 | 22 | 23 | 5 | 1 | 17 | 15 (0.88) | 23 | 6 |
| FS | Space ages | 145-184 | 29 | 38 | 2 | 9 | 27 | 15 (0.56) | 38 | 11 |
| FG | guide pages and hints | - | 0 | 0 | 0 | 0 | 0 | - | 0 | 0 |
| **All** | | 1-184 | 263 | 326 | 63 | 33 | 230 | 126 (0.55) | 326 | 96 |

## Space (FS: Nanotech, Transhuman, Stellar)

| Map category | Buildings that may stand there |
|---|---:|
| Earth | 20 |
| Cislunar | 8 |
| Solar System | 8 |
| Martian | 5 |
| Lunar | 3 |
| Venusian | 2 |

20 of the 38 FS buildings may be built on Earth; 18 only in space.

## Pictures

Every building has its painted button (`Art/Interface/Buttons/Horizons/hz_<id>.dds`, master `HZ\art\prod\icon\hz_<id>.png`);
every World and National Wonder its splash (`Art/Movies/Horizons/hz_<id>.dds`, master `HZ\art\prod\splash`).
Present: 326 of 326 buttons, 96 of 96 splashes. Missing: none.
