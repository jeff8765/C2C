# Round 15 "The Long Voyages" - the numbers (from HZ\final, 2026-12-06 16:35)

Counted by `content\r15\tools\count_r15.py` from the assembled `final\` of Stage B proper (the files an install copies): the module and text files of the eight batches of the unit (LV LO LT LH LW LK LS LP; LI is pictures only) and the round-15 technologies of `Horizons_TX_CIV4TechInfos.xml`. A World Wonder is a building with iMaxGlobalInstances 1, a National Wonder one with iMaxPlayerInstances 1; a stage marker is a building without technology and price (LK: the four stages of each star, set by the ledger, never built). The era of a building is the era of its technology.

## By kind

| Kind | Number |
|---|---:|
| Technologies (in final's TX module) | 9 of 9 planned |
| Buildings that can be built | 15 |
| - World Wonders | 5 |
| - National Wonders | 2 |
| - ordinary buildings | 8 |
| Stage markers (12 stars x 4 stages) | 48 |
| Projects | 1 |
| Event triggers (stories + the ledger's pulse) | 55 |
| Event outcomes | 145 |
| Art defines in the batches' own files (LK stage markers + LO interface) | 48 + 1 |
| Text entries | 553 |
| Generated entries in the shared art-define files (final): buildings / splashes | 15 / 5 |
| Pictures in final: buttons / event pictures / splashes / screen plates | 33 / 18 / 5 / 1 |
| Python modules | 3 (HzVoyages.py 52,672 bytes, 1639 lines, HzVoyagesData.py 9,224 bytes, 88 lines, HzVoyagesScreen.py 36,421 bytes, 1011 lines) |

## By era (technologies, and the buildings / wonders / project by the era of their technology)

| Era | Technologies | World Wonders | National Wonders | Buildings | Projects |
|---|---:|---:|---:|---:|---:|
| Transhuman | 4 | 3 | 1 | 4 | 0 |
| Stellar | 5 | 2 | 1 | 4 | 1 |
| **All** | 9 | 5 | 2 | 8 | 1 |

## By batch

| Batch | Files in final (module + text) | What | Text entries |
|---|---:|---|---:|
| LV | 3 | 1 event outcome, 1 event trigger; HzVoyages.py, HzVoyagesData.py | 19 |
| LO | 2 | 1 interface art define; HzVoyagesScreen.py | 71 |
| LT | 1 | 9 technologies (their texts; the techs live in the TX module) | 36 |
| LH | 2 | 8 building, 2 National Wonder | 30 |
| LW | 3 | 5 World Wonder, 1 project | 18 |
| LK | 3 | 48 building art define, 48 stage marker | 144 |
| LS | 3 | 108 event outcome, 36 event trigger | 180 |
| LP | 3 | 36 event outcome, 18 event trigger | 55 |

## The technologies

| Technology | Era |
|---|---|
| TECH_HZ_MISSION_AUTONOMY | Transhuman |
| TECH_HZ_DELAY_TOLERANT_NETWORKING | Transhuman |
| TECH_HZ_INTERSTELLAR_DUST_SHIELDING | Transhuman |
| TECH_HZ_LOCAL_INTERSTELLAR_MEDIUM | Transhuman |
| TECH_HZ_ATMOSPHERIC_BIOSIGNATURES | Stellar |
| TECH_HZ_EXOCARTOGRAPHY | Stellar |
| TECH_HZ_WAIT_CALCULATION | Stellar |
| TECH_HZ_DEEP_SPACE_PARALLAX | Stellar |
| TECH_HZ_RED_DWARF_HABITABILITY | Stellar |

## The buildings, wonders and the project

| Batch | Kind | Type | Era |
|---|---|---|---|
| LH | building | BUILDING_HZ_LV_AUTONOMY_TESTBED | Transhuman |
| LH | building | BUILDING_HZ_LV_CUSTODY_RELAY | Transhuman |
| LH | building | BUILDING_HZ_LV_DUST_RANGE | Transhuman |
| LH | building | BUILDING_HZ_LV_HELIOPAUSE_OBSERVATORY | Transhuman |
| LH | building | BUILDING_HZ_LV_EARTHSHINE_OBSERVATORY | Stellar |
| LH | building | BUILDING_HZ_LV_LIGHT_CURVE_WORKS | Stellar |
| LH | building | BUILDING_HZ_LV_PARALLAX_BASELINE | Stellar |
| LH | building | BUILDING_HZ_LV_TERMINATOR_LAB | Stellar |
| LH | National Wonder | BUILDING_HZ_LV_LONG_WATCH_RECEIVER | Transhuman |
| LH | National Wonder | BUILDING_HZ_LV_WAIT_BUREAU | Stellar |
| LW | World Wonder | BUILDING_HZ_LV_PROJECT_LYRA | Transhuman |
| LW | World Wonder | BUILDING_HZ_LV_PROJECT_HYPERION | Transhuman |
| LW | World Wonder | BUILDING_HZ_LV_IMAP | Transhuman |
| LW | World Wonder | BUILDING_HZ_LV_LIFE_INTERFEROMETER | Stellar |
| LW | World Wonder | BUILDING_HZ_LV_EXO_EARTH_IMAGER | Stellar |
| LW | project | PROJECT_HZ_LV_ATLAS | Stellar |
