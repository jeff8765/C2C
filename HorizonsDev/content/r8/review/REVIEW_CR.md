ACCEPTED (after fixes applied by the reviewer, 2026-11-15)

# Review of batch CR - "the Wall" (fortification and defence works)

Reviewer `r8-rev-threads-3`, 2026-11-15, under `DECISIONS_R8.md`. Snapshot before my edits:
`review\_work\r8-rev-threads-3\before\CR\`. Helpers: `review\_work\r8-rev-threads-3\live.py`, `refs.py` (every live
or staged entry that names a Type).

Checks at the end (final plan of 08:50):
* `gen_cr.py` -> 15 buildings (NW 2, REG 9, WW 4), 73 texts, 28 art rows, 10 re-homes
* `verify_cr.py` -> `15 buildings (NW 2, REG 9, WW 4), 3 space, 7 Preparedness sources [2, 2, 5, 5, 5, 10, 10],
  Warden slots 2, 7 technologies, 10 re-homes, 0 problems`
* `validate_r8.py staging\CR` -> `ERRORS: 0   WARNINGS: 2` (the two re-homes refused by the acceptance rule, finding 7)
* `names_r8.py --batch CR` -> 0 clashes

## Findings

1. **FIX (applied)** - Fortification keeps an arrow from Monarchy, which is younger than Jericho (DECISIONS_R8 list of
   22). The pedia said "walls grew with the power of Monarchy". Now: "Jericho's tower is older than any known king;
   later the greatest walls were raised by the rulers of Monarchy, who alone could command years of labour" - the
   true order, with the neighbour still named for the checker.
2. **FIX (applied)** - duplicate quotations with batch CU (a scan of every staged `_QUOTE`): Integrated Air Defense
   used Baldwin's "the bomber will always get through" (CU's Civil Defense quotes the same speech - and it is the
   civil-defence sentence: "the man in the street"); Asteroid Deflection used the same Sagan sentence from Pale Blue
   Dot as CU's Civilizational Refuges. Replaced in CR: Integrated Air Defense -> "Never in the field of human conflict
   was so much owed by so many to so few." - Winston Churchill (House of Commons, 20 August 1940, on the fighter
   pilots of the Battle of Britain, which the pedia ends with); Asteroid Deflection -> "Gravitational tractor for
   towing asteroids." - Edward Lu and Stanley Love, Nature, 2005 (the title of the paper the pedia already names; a
   title is an honest epigraph under DECISIONS rule 4). Neither occurs anywhere in the live or staged texts; quote
   sources updated in the table.
3. **FIX (applied)** - Missile Defense pedia: "The ABM Treaty of 1972 limited each side to 100 interceptors" - the
   treaty allowed two sites of 100; the 1974 protocol cut it to one. Now "The ABM Treaty of 1972, with its protocol
   of 1974, limited each side to one site of 100 interceptors."
4. **FIX (applied)** - capstone `BUILDING_HZ_CAPSTONE_WALL` gave +2 gold +1 research per Frontier Magazine (+4 per city
   with both targets): round 7's capstone size rule (REVIEW_R7 finding 1) -> +1 gold +1 research (3 per city).
5. **NOTE** - Directed-Energy Deflection against the final plan (x145, column 118, arrow from Photonic Satellites,
   required by Planetary Defenses): pedia and strategy name both; costs follow column 118 (Laser Ablation Station
   6655, DE-STAR Array 39930). The Lubin quotation is the first sentence of the abstract of arXiv:1604.03511.
6. **NOTE** - capstone "Mezieres School of Engineering" on Bastion Fortification (x58 of x33-x145, third of seven): early
   for "the middle or later part", but the school (1748) is the Bastion's own and both prerequisites (Siege Granary,
   Frontier Magazine) never obsolete, take Or-lists over the whole wall and barracks chains (no replaced building
   locks them out) and Grains is an early manufactured good. Never obsolete, no replacement, `bNeverCapture`,
   tradition block before `<MapCategoryTypes>`. As a prerequisite of the Filters' "Long Vigil" it is buildable in any
   later era. Kept.
7. **NOTE** - re-homes, dependants checked by hand (`refs.py`): Hadrian's Wall (35 -> 31, earlier) is named only by
   the Roman and English culture buildings as a production bonus; Blarney Castle (48 -> 49) by the Celtic culture
   building (production bonus) and its own visit event; Castle Keep (43 -> 49) by Monarchy civic and traits only;
   Muiderslot (42 -> 49) by nothing; City Gatehouse and Watch Tower move earlier; Star Fort stays in its column; the
   Asteroid Deflection System (95 -> 98) is in the P2K reward unit's list of seven buildable buildings - nothing
   stranded. Under the acceptance rule of 09:10 `validate_r8.py` refuses Anti-Missile Batteries (d +11) and Spaceguard
   (d -38): both stay where they are; no CR text says they move (the Asteroid Deflection pedia's "Spaceguard Survey"
   is the 1992 NASA study), so nothing to edit.
8. **NOTE** - play: the wall-line Or-lists are complete; wonders' population gates are on culture / defence wonders
   only (no feeding wonder gated); Preparedness 2/2/5/5/5/10/10 - the two large are the Cheyenne Mountain Complex
   (NW) and the Laser Ablation Station (a late city-scale system in space, which YP's table allows); Warden slots on
   the Observer Corps Post and the Impact Warning Office. Space buildings carry no per-citizen effect.
9. **NOTE** - other quotations genuine and correctly attributed: Gilgamesh I (Kovacs), the Anglo-Saxon Chronicle 1137
   (Ingram), Machiavelli, The Prince XX (Marriott), Reagan, 23 March 1983 (ellipsis marked).

10. **FIX (applied, from `review\OVERLAPS_R8.md`)** - the Palmanova pedia's sentence on the town nobody wanted to live
   in and the pardoned criminals of 1622 is story ZF E04_EMPTY_STAR's anecdote: cut, nothing else changed. Checks
   unchanged (0 problems; 0 errors, the same 2 re-home warnings).

## Files changed by the reviewer

`staging\CR\_work\gen_cr.py` (table only) and the regenerated outputs. `notes_CR.md` not edited (this review is the
record).
