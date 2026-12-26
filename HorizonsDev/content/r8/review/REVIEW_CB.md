ACCEPTED (after fixes, 2026-11-15 10:45) - fixes applied by the reviewer through `staging\CB\_work\gen_cb.py`

# Review of batch CB "the Brush" (round 8) - reviewer r8-rev-threads-1

After the changes: `gen_cb.py` -> 14 buildings (NW 1, REG 9, WW 4), 6 re-homes; `verify_cb.py` -> 0 problems;
`validate_r8.py staging\CB` -> ERRORS 0 WARNINGS 0; `names_r8.py --batch CB` -> 0 clashes. The generator was first
re-run against the final plan.

## Findings

1. FIX (applied) - capstone per-building bonus (round-7 review finding 1, no value 2): `BUILDING_HZ_CAPSTONE_BRUSH`
   (Royal Academy of Arts) gives every Scroll Painters' Studio +1 culture instead of +2 (a city with both buildings
   gets 3 instead of 4). Summary changed.
2. FIX (applied) - commerce percent on an ordinary building (round-7 finding 2; live ordinary buildings give at most
   +1 percent): `BUILDING_HZ_POSTER_PRINTER` gold +5 -> +1 percent, flat gold 2 -> 3.
3. FIX (applied) - continuous population gates on the two wonders whose happiness reaches other cities:
   `BUILDING_HZ_AKROTIRI` (4) and `BUILDING_HZ_BRITISH_MUSEUM` (8) now use the one-time `ConstructCondition` Greater
   ATTRIBUTE_POPULATION (helper `pop_once`; `CvCity::checkBuildings` CvCity.cpp 20623-20634). The generator and
   `verify_cb.py` check tag order against the schema's BuildingInfo list, which lacks `ConstructCondition` (the DLL
   reads it; building files are not schema-validated): both now place it right after `PrereqTech`, as the installed
   round-7 batches do. NOTE: Travelers among Mountains and Streams (6) and Cybernetic Serendipity (12) keep
   `iPrereqPopulation`.
4. NOTE - the author's doubt on "+1 happiness in every city with a Museum / Fresco Mural": kept at +1. It is the live
   pattern exactly: Giverny +1 per Art Gallery (c68), Bayreuth +1 per Opera House, Westminster Hall +1 per
   Courthouse, Baths of Caracalla +1 per Bath House; at Akrotiri's column the Ark of the Covenant gives +1 in every
   city (c26) and Hero's Automaton Theatre +1 per Theatre (c34) - about sixty live World and National Wonders give
   happiness beyond their own city, per building or as `iGlobalHappiness` (`_work\r8-rev-threads-1\bhappy_scan.py`). In the player's megacities +1 happiness is negligible; with the one-time
   gate (finding 3) it can no longer switch off.
5. NOTE - quotations: the Guo Xi seasons passage is genuine (Linquan gaozhi); its English is cited to Grousset, The
   Rise and Splendour of the Chinese Empire, p. 195 - a solid published secondary source (DECISIONS item 4): kept.
   Ovid (Brookes More, Perseus), Vasari (Maclehose, Gutenberg), Senefelder (Muller 1911), Reynolds Discourse VI,
   Topffer's Jabot preface, Lovelace's Note G - as recorded in `notes_CB.md` and as I know them. Nees's remark inside
   the Generative Art Studio pedia is the one Wikipedia quotes from the ZKM exhibition.
6. NOTE - facts spot-checked (Hohle Fels 2008, the Lion-man 1939, Dolni Vestonice, Akrotiri and Marinatos 1967, the
   Spring Fresco 1970, Giotto c. 1305, Masaccio, Guo Xi 1072, Moran 1871, Senefelder 1796 / 1799, Engelmann 1837,
   Niepce 1822, Louvre 10 August 1793 with 537 paintings, British Museum 1753 / 15 January 1759 / Rosetta 1802 /
   Reading Room 1857, Royal Academy 10 December 1768 and 25 April 1769, Topffer 1833, Yellow Kid, Little Nemo 1905,
   Gertie 1914, Tezuka 1947, Tokiwa-so, Nees February 1965, Howard Wise April 1965, Cybernetic Serendipity 2 August -
   20 October 1968) - consistent with what I know.
7. NOTE - re-homes (proposals): the later moves (Lion-man 6 -> 9, Venus of Willendorf 7 -> 9, Fresco Mural 20 -> 26,
   Digital Art Museum 91 -> 93) strand nothing. For the Fresco Mural I read the DLL: Cave Paintings (obsolete at
   Literature) passes to it through `ObsoletesToBuilding`, which grants the successor without asking for its
   technology (CvCity.cpp 22297-22312), so no city loses its paintings; Lascaux Paints lists it in an OR list with
   Cave Paintings; the other mentions are trait, outcome and production entries. The Digital Art Museum is
   borderline (a museum of digital art rather than the craft itself) - left to the coordinator and the round-8 tool.
8. NOTE - ownership and names: museums, galleries, academies of art and picture printing are CB's (guide 4.6; themes
   G04, G18 and comics); the Royal Academy of Arts and the British Museum are institutions of long standing. Ordinary
   Dye from the Egyptian Blue Workshop is one more producer of a common good (accepted, as round 7 accepted such).

`notes_CB.md` predates these changes; this file is the record.
