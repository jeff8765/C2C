ACCEPTED (no change needed, 2026-11-15 10:10)

# Review of batch CW "the Wheel" (land transport) - reviewer r8-rev-threads-2

Read: `gen_cw.py` output (all 14 buildings), all technology texts, `notes_CW.md`, `rehome_CW.tsv`; every building
against live buildings of its cost column (`_work\r8-rev-threads-2\peers_CW.txt`), live trade-route-yield and
worker-speed modifiers, every bonus's `TechCityTrade`; the capstone's tag order. Snapshot: `_work\r8-rev-threads-2\before\CW\`.

Runs (generator re-run against the final plan of 08:50; no cost changed): `gen_cw.py` -> 14 buildings; `verify_cw.py`
-> 0 problems; `validate_r8.py staging\CW` -> ERRORS 0, WARNINGS 2 (the two refused re-homes, item 4);
`names_r8.py --batch CW` -> 0 clashes.

## Findings

1. NOTE - balance: inside the live envelope throughout. Trade-route yield +10 / +10 / +15 on the Stagecoach Office,
   Road Research Laboratory and High-Speed Rail Station (live ordinary: Port 10, Commercial Port 15, Shopping District
   10, bridges 8-14); +1 trade route on the Industrial Interurban Railway (live Industrial ordinary buildings give
   routes); worker speed +10 on the Colossus of Djehutihotep and +10 on the capstone (live wonders 25-50).
2. NOTE - capstone `BUILDING_HZ_CAPSTONE_WHEEL` "International Road Congress" (Paris 1908, the founding body of a
   living association - DECISIONS 2): no ObsoleteTech, `bNeverCapture`, tradition block before `MapCategoryTypes`,
   Stagecoach Office and Interurban Railway never obsolete and are never replaced; +3 gold per city.
3. NOTE - the Colossus of Djehutihotep (about 1900 BC) stands on a Prehistoric technology, earlier than its date; it
   is the classic picture of sledge haulage and the thread has no Ancient technology, so accepted.
4. NOTE - re-homes against the acceptance rule of DECISIONS_R8 (09:10): Street Cars (+7), Toll House (+6) and Traffic
   Engineering Agency (-3) pass; Traffic Signals (+23 in the tool's columns) and Electric Vehicle Recharging Station
   (+16) are REFUSED and stay where they are. No CW text says that either moves (checked: the only re-home name in
   the texts is Street Cars), and Traffic Control and Electric Vehicles still unlock their own buildings.
5. NOTE - space: Pressurized Rover Garage (LUNAR + MARTIAN) and Mars Traverse Depot (MARTIAN), flat yields,
   `iHurryCostModifier 10000`, house cost. The depot's education 3 does nothing off Earth - harmless.
6. NOTE - quotations checked: Breasted's Djehutihotep inscription, Adam Smith WN V.i.3, Joyce's "Aeolus", the
   Locomotives Act 1865, Dickens's Dombey and Son ch. XX, the Nobel press release of 9 October 2019, David Scott at
   Hadley. Spot-checked: turnpike Act 1663 / trusts 1706, McAdam 1816, Lichterfelde 16 May 1881, Sprague's Richmond
   2 February 1888, Knight's signal 1868, Cleveland August 1914, Potts 1920, Tokaido Shinkansen 1 October 1964,
   574.8 km/h in 2007, Jenatzy 1899, Lunokhod 1 and Apollo 15's 27.9 km: correct. Story overlaps were already
   removed by the author (stories reviewer agrees).
