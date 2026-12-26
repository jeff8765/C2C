# Review of batch FU (round 17 "Mosaic", Atomic II) - r17-rev3, 2026-12-19

Handed back 20:20 (notes_FU.md written, validator ERRORS 0, 30 of 30 staged); I waited until no file had changed for
three minutes before starting.

## 1. Rebuild and re-check (before -> after)

| check | before | after |
|---|---|---|
| gen_fu.py | 30 items written | 30 items written |
| names --batch FU | 0 clashes | 0 clashes |
| validate_r17.py | ERRORS: 0 WARNINGS: 0 | ERRORS: 0 WARNINGS: 0 |
| cost_r17.py check | 0 PRICE / WEAK | 0 PRICE / WEAK |
| value_r17.py | 30 buildings, 0 flagged, production share 0.43 | same |
| verify_fu.py | VERIFY: OK | VERIFY: OK (its splash rule now also wants NW splashes) |

## 2. Against the plan

28 plan rows, need 30, staged 30 (REG 21, NW 5, WW 4; wonders 9 of 30); every row met, PrereqTech = row technology,
no religion / corporation / civic / bonus gate (power and coast only). Need-2 rows with no WW: Atompunk WW + ordinary,
Astrogeology NW + ordinary (decision 8).

## 3. Worth building - changes (value parts read item by item)

- **Theme Building** (WW): tourism 15 was the largest part (decision 8). Now 10, as the other round-17 landmarks.
  10.21 -> 9.51 per 1,000.
- **Miller-Urey Experiment** (WW): research 24 stood far above the era's science wonders (Einstein Tower 15, Solvay
  16, Asilomar 18). Now research 16, +15 percent research, Great Scientist 6. 7.97 -> 7.62 (median 7.5).
- **Mission Control Centre**: +15 percent space production (unmodelled) had no ordinary precedent above 10 (Propellant
  Casting Plant 10, Rocket Test Stand 5); cut to 10. Value tool unchanged (8.14).
- **Combat Training Centre**: +10 percent Great General points is PLAYER-WIDE; small; live ordinary precedent of the
  age Kriegsspiel Room (+15) - kept, named in the notes.
- **Gaming Control Board** (NW): crime -3 is its biggest part (23 of 40) - kept by decision 12 (a regulator's whole
  point is keeping crime out of the casinos; band holds, 14.99 under p75 16.7).
- **National Wonders** (5): had no MovieDefineTag and no splash. As in FT: writer gives NWs the movie tag and a splash
  row; five splash briefs written (Gaming Control Board office with neon outside, lakebed with a bomber dropping a
  rocket plane, White Sands launch, meteor-crater field training, a demonstration count of paper ballots).
- Read against live neighbours (`neigh_FU.txt`; each item names what it stands beside): no renamed copy (Videoconference
  Studio replaced the author's Telecottage for that reason). Production 9 of 21 ordinary (0.43); the workplaces
  (boatyard, works, workshop, welding line, machinery ring) carry hammers.
- Life (4.7): nothing obsoletes - same reasoning as `..\..\FI\_work\review_FI.md` 3.

## 4. Theme and names

- **Electoral Reform Society -> shown as "Proportional Representation Society".** The ERS is a living lobby group
  (source page Enid_Lakeman: "was and still is a lobby group"); PRIMER 5 forbids living organisations as item names and
  says use the historical founding body. The old name was in use 1884-1958 (Lakeman joined it in 1946), inside the
  technology's age, so decision 14 holds. Type and art id kept (no clash forces a rename); claim moved
  (`--release FU "Electoral Reform Society"`, `--mine FU BUILDING_HZ_ELECTORAL_REFORM_SOCIETY="Proportional
  Representation Society"`); pedia re-told from the founding, the 1958 renaming stated.
- World Wonders as dated feats (Asilomar Conference 1975, Miller-Urey Experiment 1952, Canada Geographic Information
  System 1960s), as FT's Solvay Conference: each is a famous real work or feat that defines its technology; decision 12
  keeps a feat anchor when it carries the item - I find all three do (CGIS is the weakest: the first working GIS).
- Other item names checked for living bodies: Gaming Control Board, Mission Control Centre, Astrogeology Centre,
  Machinery Ring, Mural Arts Centre are generic names of kinds of institution; Theme Building is the monument itself.

## 5. Facts

The author checked every text with `chk.py`. Mine: every number of every pedia occurs in the sources
(`..\..\FT\_work\rev_nums.py`; 178,000 is the German page's 178.000); spot-checked Theme Building (25 June 1961, 1993,
15 feet), NAMFREL (90,000 stations, Marcos), Miller-Urey (1952, Science May 1953), ERS (January 1884, Lubbock,
Dodgson, 1920 Irish elections, 1958 via the Lakeman page). No error found.

## 6. Text rules

ASCII, word windows (the re-told PRS pedia 157 words), no ':' in names; Paul Berg (Asilomar) died 2023, no other
person who might be living is named in an item name; crime (graffiti, vote fraud) told plainly.

## 7. Art requests

39 rows (30 buttons, 4 WW + 5 NW splashes); silhouettes differ (rocket plane on a lakebed vs rocket on a rail vs
saucer on arches).

## Open

- Stage B: movie defines for FU's 5 National Wonders too (with FI 2, FT 1).
