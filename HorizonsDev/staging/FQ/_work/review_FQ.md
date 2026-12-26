# Review of batch FQ (Ancient I, columns 21-27) - r17-rev1, 2026-12-19

Generator before my edits kept as `_work\gen_fq.py.pre_rev1`. Helpers (from FP): `FP\_work\neigh_rev.py` ->
`_work\neigh_rev.txt` (each item beside live core buildings of its class and column), `FP\_work\flat_rev.py 19 30` ->
`_work\flat_rev.txt` (flat yields of the 373 live core ordinary buildings of columns 19-30).

## 1. Checks, before -> after

| check | before | after |
|---|---|---|
| `validate_r17.py staging\FQ` | ERRORS: 0 WARNINGS: 0 | ERRORS: 0 WARNINGS: 0 |
| `value_r17.py staging\FQ` | 22 buildings, 0 flagged, 0.50 (1 flagged for a moment by my first FP Weapon Store change - fixed in FP) | 22 buildings, 0 flagged, production share 0.50 |
| `cost_r17.py check` | 0 PRICE / WEAK | 0 PRICE / WEAK |
| `names_r17.py --batch FQ` | 0 clashes | 0 clashes (no name or Type changed) |
| `verify_fq.py` | OK | OK |

## 2. Against the plan

16 plan rows, need 22, staged 22 (REG 14, NW 3, WW 5; wonders 8 of 22). Every row met; every item general; no resource
gate (bonuses only make buildings better); gates: river (Heit el-Ghurab), fresh water (Flax Retting Pond), hills (Great
Orme), coast (Raiders' Beach Camp). Need-2 rows: Caste System, Ancestor Worship, Polytheism, Falconry each an ordinary
+ a wonder; Pulley and Piracy two ordinary buildings (decision 8: no free true anchor - agreed). No Global* / player-wide
tag (Grand Falconer's recon XP is city-local). No ObsoleteTech: the items stand beside live buildings that also run
late (notes 2) - accepted by 4.7 (life is unbounded).

## 3. Worth and scale

Live core ordinary buildings of columns 19-30 carry 1-2 small lines; flat hammers of 2 are rare (Wheelwright, Stone
Quarry, Smith (Bronze)), and ungated flat gold tops out at 3 (Tapestry Maker's Workshop; the 5-6 gold mines are
resource-gated). Ours mostly +2 production with one or two small lines - at the top of the core scale but not above it.
Changed:

- **Hoisting Yard** (Pulley): +2 production +10 percent production was the live **Pulley Wheel** (same technology,
  +10 percent production, gated on Rope) plus two free hammers and no gate - it made the live building pointless.
  Modifier removed; now +2 production, +1 gold (crews hired out), +10 defence (raising walls). (A version without the
  defence line was DOMINATED by FP's Axe Maker's Bench.) Value 2.97 -> 3.50 (24.0 per 1,000, pct 62).
- **Plunder Market** (Piracy): +6 gold flat ungated was twice the core's ungated top. Spread (decision 8): +3 gold,
  +1 trade route (traders who ask no questions), +1 happiness, crime +1. Value 4.65 -> 3.75 (23.4, pct 60).
- **Karum of Kanesh** (WW): +10 gold flat was the one large number. Spread into what a trading colony is: +2 trade
  routes (was 1), +50 percent trade route yield (was 25), +6 gold, 2 Merchant slots, Great Merchant 2. Value 14.00 ->
  13.05 (14.9 per 1,000, median 14.7).

Judged and kept: Medjay Post (one line, crime -2 a turn, p70 - the core's police buildings are as plain); Draw Well
(+2 health +1 food beside the FOR-SHOW Town Well, which gives fresh water); Hawk Mews beside the live FOR-SHOW Falconer
(+1 food +1 espionage) - ours is stronger but different; Exchequer NW (+6 gold, +20 percent gold, -25 percent
maintenance) at the NW median; World Wonders 1.0-1.4 x the era median.

## 4. Theme

All World Wonders lie in the Ancient era by date (Heit el-Ghurab c. 2500 BC, Hal Saflieni c. 4000-2500 BC, White
Temple late 4th millennium BC, Kanesh early 2nd millennium BC, Great Orme 1700-1400 BC). The two medieval National
Wonders (Exchequer on Abacus, Grand Falconer's Office on Falconry) are institutions every nation could found and their
texts are plain that the records are medieval; NWs carry no date rule - kept, noted for the coordinator. Great Orme on
Fire-Setting: the text claims nothing about fire-setting there (the sources do not say it), and the mine is the era's
defining mine - kept.

## 5. Facts

Spot-checked against `_work\src` (the author's fetched extracts): Heit el-Ghurab (Lehner since 1988, galleries of up to
40, Redding's 11 cattle / 30 sheep and goats), Deir el-Medina (Thutmose I, 68 houses, three times the rate, strike),
Tell Asmar (names and prayers on the back), Kultepe (Zizizi a moneylender, letters), Great Orme (4,000 years,
1700-1400 BC, 1600 BC, 1,760 t, 2,000 t bronze, late 17th century), Exchequer (1110, 1180, c. 1200, 1210). All found.
No text changed for facts.

## 6. Text rules

ASCII, no percent sign, no ':' in a Description (validator clean); piracy and police in museum tone; Chinese ancestor
veneration and holy wells described with respect from their sources.

## 7. Art requests

Two near-identical silhouettes fixed: Hoisting Yard (was a frame with a rope over a wheel - same as the Draw Well) is now
a tall shear-leg crane with a block and tackle raising a block onto a wall; Hawk Mews (was a hooded falcon on a perch -
same as the Grand Falconer's falcon on a fist) is now a slatted timber shed with hawks on block perches. 22 icon + 5
splash rows.

## 8. Open

- `notes_FQ.md` lists the old effects of Hoisting Yard, Plunder Market and Karum of Kanesh; this review is the current
  word.
- Coordinator: two medieval-anchored National Wonders on Ancient technologies (Exchequer, Grand Falconer's Office).

## 9. Decision 14 - the two medieval National Wonders renamed (2026-12-19)

- **Exchequer -> Royal Counting Table** (`BUILDING_HZ_ROYAL_COUNTING_TABLE`, art `hz_royal_counting_table`), Abacus.
  Re-told from `src\rev_Abacus.txt` (fetched): Sumerian counting board 2700-2300 BC, Herodotus on the Egyptians' pebbles,
  the Greek counting table of wood or marble with counters, Persian use from about 600 BC, the Darius Vase (found 1851)
  with a treasurer moving counters, the Salamis Tablet (about 300 BC, 149 cm marble, oldest counting board found); the
  English Exchequer only as its famous descendant. Effects unchanged (+6 gold, +20 percent gold, -25 percent
  maintenance; 18.3 per 1,000, NW median 18.0).
- **Grand Falconer's Office -> Royal Hawk House** (`BUILDING_HZ_ROYAL_HAWK_HOUSE`, art `hz_royal_hawk_house`),
  Falconry. Re-told from `src\Falconry.txt` (Mesopotamia c. 2000 BC, disputed; Chinese records by 680 BC) and
  `src\rev_Takagari.txt` (fetched: Nihon Shoki, falconry brought in 359 by Sakenokimi of Baekje under Emperor Nintoku;
  the court sought to keep it to itself); the Grand Falconer of France (1406 to the Revolution) only as the famous
  descendant. Effects unchanged (+4 culture, +2 happiness, recon XP 2; 19.2 per 1,000). Icon: a royal falconer on
  horseback with a hawk on his fist (differs from the Hawk Mews shed).
- Old claims released, new ones claimed (`names_r17.py --release / --mine FQ`); art rows regenerated (no old id left in
  XML, texts or `art_FQ.tsv`). Checks after: validator 0 / 0, value 22, 0 flagged, cost 0, names 0 clashes, verify OK.

## 10. Obsolescence (lead's order 3)

FQ had no ObsoleteTech. Printed the live core neighbours of each craft (`_work\obs_rev.txt`, `_work\obs_rev.py 19 34`):
Ancient core craft buildings retire late into their industrial successors. Ours now retire at the same technology as
the neighbour (no successor granted - the live neighbour grants its own):

| item | live neighbour | ObsoleteTech (live col) |
|---|---|---|
| Medjay Post | Town Watch | Warrants and Decrees (56) |
| Dream Incubation Hall | Trance Hut (same tech) | Nanotroids (171) |
| Flax Retting Pond | Weaver | Rapid Prototyping (137) |
| Votive Statue Workshop | Sculptor's Workshop | Rapid Prototyping (137) |
| Ration Bowl Workshop | Potter's Hut | Assembly Line (85) |
| Cupellation Hearth | Smelter / Smith (Lead) (same tech) | Atomic Scale Engineering (177) |
| Hoisting Yard | Pulley Wheel (same tech) | Steam Power (82) |
| Draw Well | Town Well | New Urbanism (114) |
| Healing Well | Acupuncturist's Shop (same tech) | Nanotroids (171) |
| Hawk Mews | Falconer (same tech) | Environmental Economics (154) |
| Wool Scouring Yard | Soap Maker (same tech) | Novus Chemistry (150) |

Not retiring, as their neighbours: Ancestral Hall (Shrine), Raiders' Beach Camp and Plunder Market (Smuggler's
Shanty); wonders. Checks after: validator 0 / 0, value 22, 0 flagged, cost 0, verify OK.

## 11. Decision 16 - National Wonders get a movie tag and a splash (2026-12-19)

- What changed (old emitter kept as `emit_r17a2.py.pre_rev1_d16`):
  - `emit_r17a2.py` now writes `MovieDefineTag ART_DEF_MOVIE_<key>` for National Wonders, after ArtDefineTag.
  - It also writes a `splash` row for each National Wonder in `art_FQ.tsv`.
  - `gen_fq.py` gives the three National Wonders a splash and a palette each:
    - Artisans' Village: the walled tomb-builders' village;
    - Royal Hawk House: a royal hawking party leaving the palace gate;
    - Royal Counting Table: a Persian treasury hall with the marble table and its counters.
  - `verify_fq.py` now requires a splash row for National Wonders too.
  - The same emitter was copied to FH, which has no National Wonder, so FH's output is unchanged.
- After the change: movie tags 8, splash rows 8 (5 World Wonders + 3 National Wonders). Validator 0/0; value 22, 0 flagged, 0.50; cost 0; verify OK; names 0 clashes.
