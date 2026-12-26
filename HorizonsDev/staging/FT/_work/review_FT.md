# Review of batch FT (round 17 "Mosaic", Atomic I) - r17-rev3, 2026-12-19

## 1. Rebuild and re-check (before -> after)

| check | before | after |
|---|---|---|
| gen_ft.py | 28 items written | 28 items written |
| names --batch FT | 0 clashes | 0 clashes |
| validate_r17.py | ERRORS: 0 WARNINGS: 0 | ERRORS: 0 WARNINGS: 0 |
| cost_r17.py check | 0 PRICE / WEAK | 0 PRICE / WEAK |
| value_r17.py | 28 buildings, 0 flagged, production share 0.60 | 28 buildings, 0 flagged, production share 0.60 |
| verify_ft.py | VERIFY: OK | VERIFY: OK (its splash rule now also wants a NW splash) |

## 2. Against the plan

22 plan rows, need 28, staged 28 (REG 20, NW 1, WW 7; wonders 8 of 28); every row met, every PrereqTech = its row's
technology, no religion / corporation / civic / bonus gate (5 ordinary need power - continuous, common by column 101).
Need-2 rows with no WW today each got one ordinary + one wonder (Propaganda: the Ministry of Information NW, allowed
by decision 8).

## 3. Worth building - changes

All in band before and after. Value parts read item by item (`..\..\FI\_work\parts_r17.py staging\FT`):
- **Cu Chi Tunnels** (WW): tourism 20 was half the item's value (decision 8, one filler number). Now tourism 10,
  gold 4 -> 8 (visitors), espionage 3 (the tunnels' message routes) beside the espionage defence. 9.96 -> 9.93 per 1,000.
- **International Ice Patrol** (WW): gold 14 was the bulk. Now gold 8 and +2 trade routes in place of +1 (the safe
  lanes are the point). 8.44 -> 8.44.
- **Rocket Tracking Station**: research 7 was its only modelled effect. Now research 4 + 5 percent research; the
  +10 percent space production (unmodelled) has live ordinary precedents (Propellant Casting Plant 10, Rocket Test
  Stand 5). 7.81 -> 7.30 (median 6.7).
- **Machine Gun Training Centre**: its +10 percent Great General points are PLAYER-WIDE (memory note: the tag is
  empire-wide). Small; live ordinary precedent of the age = Kriegsspiel Room (+15). Kept, precedent written into the
  notes.
- **Ministry of Information** (NW): had no MovieDefineTag and no splash. 221 of 223 live pack National Wonders carry a
  movie tag and PRIMER 4.2 asks for tag + splash; FI's two NWs have both. Writer `wlib_r17.py` now gives NWs the movie
  tag and a splash row; splash brief written (Senate House in wartime). Stage B must generate movie defines for NWs as
  well as WWs (FI and FT).
- Read against live neighbours (`neigh_FT.txt`): Bell Labs, Kariba Dam, Toy Store, Automated Firing Range ... - no
  renamed copy; production in 12 of 20 ordinary, every workplace (works, yard, foundry, depot, plant, refinery) has
  hammers.
- Life (4.7): nothing obsoletes; as for FI (`..\..\FI\_work\review_FI.md` 3) retiring into a core megacomplex
  without XR's fold would only strip effects, and round 17 cannot fold. Kept.

## 4. Theme

Military rows get what stands behind the units (training, proving, repair, medical, yard); Biological Warfare gets
the treaty, not a plant. Dieselpunk's Civilopedia is a fiction genre: its items are real (Pioneer Zephyr 1934,
diesel works). Decision 13: Propaganda carries a ministry and a broadcasting station, no house of worship. Every
WW date (1911/1927 - 1972) sits in a technology of its subject (decision 10); Solvay: the councils cover physics
AND chemistry (source), fits Physical Chemistry.

## 5. Facts

The author checked every text against the fetched pages (`chk.py`). Mine: every number of every pedia occurs in the
sources (`rev_nums.py`); spot-checked against the page text: Unite 337 flats / 23 layouts / 12 storeys; Einstein
Tower 1917 / 1919-21 / 1924, "organic"; Photomontage Grosz quote (May 1916), 240 montages, Gestapo list; Pioneer
Zephyr 660 hp, 13 h 5 min, film; BWC Caffa 1346, 1925, first multilateral ban, 189 parties (May 2025); Cu Chi
121 km, tunnel rats; MGC Belton Park, Camiers, 170,500 / 62,049 / 12,498, 1922; Ministry of Information Beaverbrook
1918, class-bound poster, Bracken "lecturing"; Nimonic 80 1941, W.2B; Holiday camps 1894 / 1906 / 1920 / Hayling 1931
/ Seaton / red blazers / Clacton; Ice Patrol Chester and Birmingham, 1931 third ship, wreath on 15 April; Solvay
17 of 29 laureates. Fixed: Landing Craft Yard "More than 23,358 were built" (the page's own odd wording; its body
gives 23,358) -> "Higgins Industries and its licensees built 23,358 of them".

## 6. Text rules

ASCII, no percent sign, no ':' in names (writer asserts + validator). Weapons, the Hiroshima bomb, the Vietnam War
and biological weapons are told as museum labels; Vietnam and its government named with respect. Living companies
appear only inside texts (Vatican Radio, Butlin's camps by their founders' names), never as item names.

## 7. Art requests

36 rows (28 buttons, 7 WW + 1 NW splash). Briefs say shape, material, setting; the two tank items differ (tank on
a mud ramp vs brick barracks with a tank on a plinth). No other change.

## Open

- Stage B: movie defines for National Wonders (FI 2, FT 1).
