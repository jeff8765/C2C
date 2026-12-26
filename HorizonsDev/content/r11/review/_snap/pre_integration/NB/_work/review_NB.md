# Batch NB - review (r11-rev-u2, 2026-11-28)

Brief: `content\r11\REVIEW_BRIEF_R11.md`; decision 10 ("NA / NB: accepted (Diplomatic Protocol keeps its first-rank
unit list)"). `content\r11\TECH_PLAN_R11.final` did NOT exist; the rank technologies are checked on the current
`weave\grid_after.tsv` and must be re-checked once the plan is final (section 4).

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `validate_r11.py staging\NB` | ERRORS: 0 WARNINGS: 0 | ERRORS: 0 WARNINGS: 0 |
| `_work\verify_nb.py` | 7 lines, 28 promotions, 63 texts; 0 errors | the same |
| `names_r11.py --batch NB` | 0 clashes | 0 clashes |

A plain re-run of `gen_nb.py` gave byte-identical XML; no `FALLBACK:` line (the three round-11 technologies, Military
Treatises, Veterinary Schools and Court Ceremonial, are in `TECH_PLAN_R11.tsv`).

## 2. Rank technologies on the new grid (checked with the UE grid helper `cols_ue.newcol`)

| line | I | II | III | IV |
|---|---|---|---|---|
| Stratagems | Military Treatises x44 | Feudalism x49 | Chivalry x55 | Leadership x63 |
| Counter-Battery Fire | Military Science x79 | Radio x88 | Electronics x100 | Computer Networks x109 |
| Horse Care | Cavalry Tactics x67 | Veterinary Schools x73 | Military Science x79 | Medicine x84 |
| Replenishment at Sea | Naval Tactics x67 | Steam Power x79 | Logistics x101 | Satellites x107 |
| Night Operations | Guerrilla Warfare x99 | Electronics x100 | Laser x107 | Stealth x121 |
| Electronic Warfare | Electronics x100 | Computer Science x103 | Stealth x121 | Military Robotics x134 |
| Diplomatic Protocol | Diplomacy x38 | Court Ceremonial x45 | Nationalism x72 | Globalization x103 |
Every rank is after the cut-off (column 24) and strictly later than the rank before it; each military line's units
exist when its first rank opens (siege from x15, mounted and ships long before x67, strike teams from x7, the first
fighter at x97 before Electronics x100). Diplomatic Protocol left as written (decision 10); note for the coordinator:
the live units with `UNITCOMBAT_DIPLOMAT` are few and named (Romulus x29, Solomon x30, Adelard Godbout x73 on the
new grid), so the line mostly serves executives and any pack diplomat that carries the combat. No promotion idea that was NOT taken (Range
Tables, Field Surgery, Close Air Support, Damage Control, Point Defence, Battle Honours ...) was added.

## 3. Facts (no web check had run for NB; the weakest claims fetched for this review - factfetch 65)

| line / rank | claim | page | action |
|---|---|---|---|
| Horse Care II | Lyon school opened 1762 by a decree of 1761 | Wikipedia: Lyon "in 1761", "variously given as 1762 or 1764"; Alfort 1765 confirmed | "in the early 1760s" |
| Night Operations IV | Entebbe "about ninety minutes on the ground" | "The entire operation lasted 53 minutes"; 3-4 July 1976 and over 4,000 km confirmed | ground time removed ("flew them home the same night") |
| Replenishment II | coaled by chartered colliers, mostly foreign | 16 battleships, 16 December 1907 - 22 February 1909 confirmed; colliers contracted, most of them British | "colliers hired for the voyage, most of them British" |
| Counter-Battery IV | fire-direction computers "first issued in the 1960s" | FADAC page not reachable (404) | date removed |
| Horse Care IV | Veterinary Corps sent "most" back to service | 725,216 treated, 529,064 healed (about 73 percent) | "healed most of those it treated" |
| Stratagems I | Frontinus governor of Britain in the 70s AD | c. 74 - c. 78 AD confirmed | kept |
The other paragraphs agree with my reference knowledge (Vegetius book 4, Strategikon about 600, Machiavelli 1521, Bragg's
sound ranging from 1915, RFC wireless observation, Grisone 1550, 1812, Hawke and Quiberon Bay 1759, Service Squadron Ten
1944, Wingate February 1943, Starlight scope, laser-guided bombs 1968, Window 24-25 July 1943, Wild Weasel 1965, Mole
Cricket 19 on 9 June 1982, Amarna letters, Liutprand 949, Vienna 19 March 1815, Vienna Convention 18 April 1961). No
quotation; no living person.

## 4. Open

- Re-run `gen_nb.py`, `verify_nb.py` and the validator once `TECH_PLAN_R11.final` exists (verify rule 2 re-checks the
  climb; a dropped round-11 tech falls back to its live technology automatically).
- Game tests as the author lists them (line file loads, effects in the hover, a diplomat with free experience can take
  Diplomatic Protocol I).
