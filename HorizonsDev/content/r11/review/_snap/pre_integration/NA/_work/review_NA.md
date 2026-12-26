# Batch NA - review (r11-rev-u2, 2026-11-28)

Brief: `content\r11\REVIEW_BRIEF_R11.md`; decision 10 ("NA / NB: accepted ... +1 move traditions accepted").
`content\r11\TECH_PLAN_R11.final` did NOT exist; NA names no technology except TECH_DUMMY, so nothing here depends on
cells - only the capstone columns quoted below (from `weave\grid_after.tsv`) do.

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `validate_r11.py staging\NA` | ERRORS: 0 WARNINGS: 30 (R11-CUT X3 "granted, never earned" - intended) | the same |
| `_work\verify_na.py` | 30 traditions, 60 texts; 0 errors, 0 warnings | the same |
| `names_r11.py --batch NA` | 0 clashes | 0 clashes |

A plain re-run of `gen_na.py` gave byte-identical XML.

## 2. Traditions against the units their capstone city really trains (five checked, plus what that showed)

Capstones read in the staged thread batches (tech, column on the current grid, gates): granted by
`FreePromoTypes` to units BUILT in the capstone's city that have a listed combat (PRIMER 4.5, NT's chain).
| tradition | capstone (column, gates) | finding |
|---|---|---|
| JEWEL (aircraft only) | RJ, TECH_HZ_ROYAL_MANUFACTORIES x76, Earth, no gate | the city trains Renaissance and Industrial units for ~30 columns before the first aircraft: the tradition reached nothing for that whole time. **Changed**: combats = foot + mounted + aircraft (the Pour le Merite was the officers' decoration of every arm; the text now says "Foot, mounted and air units"). 992 qualifying units; +10 percent experience is still weaker than round 8's ARENA (+5 percent strength). |
| KILN (armour) | RK, TECH_HZ_TECHNICAL_CERAMICS x113 | armour is trainable there and then - fits |
| HARBOR (ships) | RO, TECH_HZ_ENCLOSED_DOCKS x75, `bWater` 1 | coastal city, wooden / steam ships - fits |
| CRADLE (healers) | RD, TECH_HZ_CHILD_PROTECTION x95 | healers (ambulances, medics) exist - fits |
| QUANTUM (submarines, nuclear ships) | LQ, TECH_HZ_FIELD_THEORY x94, **no water gate** | in an inland capstone city it reaches NOTHING, ever; in a coastal one only submarines (nuclear ships come ~15 columns later). Not changed here - see 4 |
The same check on every other tradition: NET (RN x94) and BEACON (LB x95) are ship traditions on capstones WITHOUT
`bWater` - same problem as QUANTUM; FATHOM has `bWater`; SWORD x91 (guns), CROWN x75, FORUM x75, TONGUE x75, COURIER
x92, BAZAAR x93, GUILD x95, FEAST x57 (troupes exist), QUEST x94, FROST x93, MIRROR x91, ALMS x119, HELIX x94, SCREEN x95
(balloons from x72), LEDGER x119 (ships or aircraft), DOME x93 fit their era. Five capstones carry no `FreePromoTypes`
yet (SADDLE, POWDER, GEAR, STREET, DOME - decision 9: the thread reviewers turn the switch on). TREK
(TECH_HZ_MASS_EMIGRATION) and TOMB (TECH_HZ_REMEMBRANCE) are not on the current grid (thread / plan matter).

## 3. Facts (the author could run one web search; weakest claims fetched for this review - factfetch 65, 66)

| tradition | claim | page | action |
|---|---|---|---|
| FORUM | levee decree: old men "carried" to the squares | Wikipedia: old men "betake themselves to the public squares" (the French "se feront porter" reads both ways) | "would go to the public squares" |
| NET | RNPS formed 1939 | infobox "1914-1919, 1939-1946"; fishermen of the reserve, trawlers and drifters, central depot Lowestoft, minesweeping and convoys confirmed | year removed, rest kept |
| TONGUE | Colbert 1669, Turkish, Arabic, Persian | fr.wikipedia: founded 18 November 1669 on Colbert's report; Turkish first, Arabic and Persian later | "in Turkish, and later in Arabic and Persian" |
| POWDER | Orban's bombard "in the winter of 1452 to 1453" | built within three months at Adrianople; no date, no ball weight on the page | "In the months before the siege of 1453"; "several hundred kilograms" kept (no figure given) |
| COURIER | relay stations "about ten miles apart" | "about 10 to 15 miles" (elsewhere 5 to 25); 75-100 miles, about 10 days, 3 April 1860 - 26 October 1861 confirmed | "at relay stations along the route" |
| LEDGER | Pepys: Clerk of the Acts 1660, Secretary 1673, lieutenants' examination 1677 | 1660 confirmed; 1677 examination confirmed (Wikipedia "Lieutenant (navy)") | kept |
| CROWN | Swiss Guard 1506 / 1527 | confirmed by the author's one web check | kept |
Other texts agree with my reference knowledge (Carrhae 53 BC, Statute of Artificers 1563, Grand Bazaar 1455-56, Pour le
Merite 1740 and 12 January 1916, Chobham 1960s, Portsmouth dock 1495, Foundling Hospital 17 October 1739 / Messiah from
1750, Solferino 1859 / Geneva 1864, Imperial War Graves Commission 21 May 1917, Edinburgh 1947, Polybius 6, Landsteiner
1901 / 1930, Fantus 1937, Jefferson to Jay 30 August 1785, Nadar 1858 / Black and King 1860, Amundsen 14 December 1911,
Fresnel at Cordouan 1823, Suomussalmi, Nautilus 17 January 1955 / August 1958, Pringle 1752, Alexandria 19 December
1941). No quotation; no living person; museum-label tone kept.

## 4. Open - for the coordinator

- **QUANTUM, NET, BEACON** are ship traditions whose capstones (LQ, RN, LB) have no `bWater`: in an inland capstone
  city they never reach a unit. Fix in the thread batches (their reviewers): `bWater` 1 on BUILDING_HZ_CAPSTONE_NET
  (fisheries) and _BEACON (lighthouses) is natural, as RO's and LA's capstones have it; for QUANTUM (physics) either
  `bWater` or a different target set in NA (e.g. QUANTUM onto LEDGER's ships + aircraft). NA was left as written
  pending that ruling.
- `notes_NA.md` (the author's file) still lists JEWEL as "aircraft"; this review file and `traditions_NA.tsv`
  (generated) carry the change.
- Game test as the author lists it (a unit built in a capstone city receives the tradition; non-qualifying units do
  not; never offered in the pick list).
