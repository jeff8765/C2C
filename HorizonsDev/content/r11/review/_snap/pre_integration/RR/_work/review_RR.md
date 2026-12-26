# Review of batch RR (the Gear) - round 11, r11-rev-t5, 2026-11-28

Plan FINAL (`TECH_PLAN_R11.final`). Generator `gen_rr.py` (pre-review copy `gen_rr.py.pre_review`), verifier
`verify_rr.py` (pre-review copy `verify_rr.py.pre_review`).

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `gen_rr.py` | `PROVISIONAL: TECH_HZ_SWARM_ROBOTICS` + `NOT IN PLAN YET` | no PROVISIONAL / NOT IN PLAN line; 14 buildings, 2 units, 76 texts, 28 art rows, 1 re-home |
| `names_r11.py --batch RR` | 0 clashes | 0 clashes |
| `validate_r11.py staging\RR` | ERRORS 5 WARNINGS 4 (unknown tech Swarm Robotics x4, R9-E7 maintenance -10 on the Servicing Depot, 4 orphan text keys) | ERRORS 0 WARNINGS 0 |
| `verify_rr.py` | ERRORS 0 WARNINGS 1 (no tradition) | ERRORS 0 WARNINGS 0 |

`verify_rr.py` now takes the thread's technologies from the plan once the marker exists (7, was the 8 draft rows).

## 2. The dropped technology (Swarm Robotics) and the rulings

- **Swarm Robotics dropped** (DECISIONS 18): four texts and the `techs_RR.tsv` row removed (its effect
  `iWorkerSpeedModifier:10` went with it; 1 of 7 technologies keeps an effect, Automata `bGoodyTech`). Content moved:
  - Earth items -> **Microelectromechanical Systems** (Information, x 135, cost column 98), the next earlier thread
    technology (decision 18: "else the next earlier one the content can honestly sit on"; the Kilobots of 2014 are
    cheap MEMS-age robots; on Self-Repairing Machines the Kilobot Swarm would have been a Transhuman wonder needing
    3.3 x its effects): Swarm Robotics Laboratory (repriced 3975 -> 2985, trimmed to +4 production +5 research so
    it does not out-earn the MEMS Foundry beside it) and the WW Kilobot Swarm (17910; value 74.0 = 1.18 x the
    Information median). MEMS's pedia gains one sentence on swarms, its Strategy names both.
  - Space items -> **Self-Repairing Machines** (Transhuman, x 162, the thread's latest): Construction Swarm Yard
    (7205; raised to +12 production +8 research +3 percent, under the Transhuman caps 15 / 60 / one percent) and the
    unit Orbital Assembly Swarm (6500; work rate 650 -> 800, because at x 162 it must beat the Transhuman Work Crew
    700 at x 158; the Swarm Rigger 1000 comes at x 170; no upgrade edges). The thread's two space buildings now both
    sit on its latest technology.
  - Nothing else in staging names the dropped technology except UE's Swarm Builders, whose generator has its own
    `prefer` fallback (integration pass).
- **Elephant Clock** stays with RR (ruling).
- **Hero's Automaton Theatre** re-home -> Automata: `rehome_check_r11.py --table`: SAFE-LATER, nothing stranded; new
  grid 37 -> 45 = 8 columns later (inside the 9-column wonder limit). Kept.
- **Repair Tender** re-home WITHDRAWN: Self-Repairing Machines is at new-grid column 162 (> 155).
- **Capstone** Institution of Mechanical Engineers: trimmed to the capstone rule EXACTLY by `tools\capstone_plan.py`'s model (investment = own iCost + the iCost of prerequisite WONDERS, `capstone_scan.py`; a thread capstone's prerequisites are ordinary buildings, so investment = own 1740): target 1.5 x 1740 x 5.63 / 1000 = **14.69**; was 37.3, now **15.00** (1.02): every Automaton Workshop and Device Maker's Workshop +1 research and 1 Great Engineer point remain (own research, production percent, Engineer slots and education removed). `bForceNoPrereqScaling 1` added after `PrereqAmountBuildings` (the position the installed round-8 capstone of CU uses). NOTE for the coordinator: of the 20 installed round-8 capstones only ONE (CU's) carries the flag; the other 19 let the count scale with the map (2 -> 4 on Giant, reviews CI / CP say "counts scale with map size as round 7's do"). I followed the stated purpose of decision 13 and the brief ("stays the stated two or three buildings on the player's Giant map", "gets bForceNoPrereqScaling") - i.e. the CU form. A SECOND note: the author's verifier (and RQ's, RX's) counted the four prerequisite ordinary buildings into the investment (RR 3060 -> 25.8, RQ / RX 5220 -> 44.1); the model does not, and decision 10's own figures for RP and RV ("against 12.5") are the own-cost form, so I used it in all five batches and changed the verifiers to it (with an upper bound 1.05 x).
- `USE_TRADITION` on: `PROMOTION_HZ_TRADITION_GEAR` (NA staged) is on the capstone; the validator knows it.
- Wonders: Elephant Clock 1.06, Jaquet-Droz 1.42, Servomechanisms Laboratory 1.02, Kilobot Swarm 1.18 x their era
  median - all inside 1.0-1.6. No empire-wide line without precedent (the wonders' global lines are per-thread-building
  commerce, as round 8's).
- Units on the new grid: Mobile Machine Shop x 116 -> Replication Mechanic x 127 = 11 columns (>= 8); Orbital Assembly
  Swarm has no upgrade target. Neither is in `UNITS_PLAN_R11.tsv`. Open, minor: Mobile Machine Shop costs 1700 (column
  median rule) against 1654 for its upgrade target.

## 3. Facts and quotations (sources: `research\factfetch\fetch_071_a1b4ed1bf4.md` + pages I fetched, see notes 4)

| item | finding | change |
|---|---|---|
| Aristotle, Politics I.4 (Jowett) | wording confirmed on Wikisource; the quote had dropped "in like manner" without marking it | the omission now lies inside the marked "..." (211 characters); source = Wikisource |
| La Mettrie | confirmed (Wikiquote, Bussey 1912); "p. 93" not confirmed | page number dropped |
| Maxwell, On Governors | opening sentence confirmed (Wikisource); "vol. 16, pp. 270-283" not found | source now "Proceedings of the Royal Society, No. 100 (1868)" as the page prints it |
| Wiener "precise economic equivalent of slave labor" | NOT FOUND | replaced by the Wikiquote wording "Any labor which competes with slave labor must accept the economic conditions of slave labor." (Human Use of Human Beings, p. 162) |
| "A stitch in time saves nine" / Fuller 1732 | Fuller attribution not found | kept as an English proverb, no printed source claimed |
| Vaucanson | flute player presented early 1738 (confirmed); duck "later that year" vs the usual 1739 - sources disagree; loom 1745 with punched cards, not a "perforated cylinder"; Jacquard "perfected" the idea | duck undated ("soon afterwards"); "punched cards"; Jacquard sentence rewritten |
| Banu Musa | the flute player is in the Book itself, not a separate treatise | "their work also describes" |
| al-Jazari | 50 machines, slot-rod pump, closed sand moulds confirmed; "twenty-five years" not found | the years removed |
| Karakuri | Takeda 1662 Osaka, whalebone springs, Tanaka's archer and writing dolls confirmed; tea doll STARTS when the cup is placed and stops when it is lifted; Karakuri Zui 1796 by Hosokawa Hanzo confirmed (ja.wikipedia) | tea-doll sentence corrected; GP note no longer says he died in 1796 |
| Sperry 1914 | "demonstrated ... in France in 1914"; hands-free / Paris not found | "demonstrated a gyroscopic autopilot in France" |
| Minorsky 1922, Black 1927, Nyquist 1932, Unimate 1961 GM New Jersey, Hubble 1993-2009, MEV-1 2020, ISS refuelling 2011, Beni and Wang 1989, IMechE 1847 Queen's Hotel / Stephenson / London 1877 / Birdcage Walk 1899 | confirmed | Birdcage Walk worded as "moved into a building of its own in 1899" (the page says purpose-built and occupied 1899, not "opened") |
| Numerical control (Parsons, Traverse City, Stulen; Air Force funding 1949; MIT 1950 Hydro-Tel and own Air Force contract; demonstration 1952; APT 1956 under Ross; Whirlwind from the Servomechanisms Laboratory; laboratory 1940, renamed 1959; Gordon S. Brown's laboratory) | confirmed (History of numerical control, John T. Parsons, Whirlwind I, APT, MIT LIDS pages) | none |
| resonant-gate transistor 1967 | Wikipedia MEMS: 1965 (prototype), the paper 1967 - disagreement | "in the mid-1960s" |
| Berkeley micromotor 1988 | not found | removed |
| Kilobot parts cost "about fourteen dollars" | "under $15" | "less than fifteen dollars"; 1,024 robots Harvard 2014 confirmed (Swarm robotics); the starfish / wrench / K shapes rest on the authors' Science-paper reading (not on the fetched page) - left, they are the paper's published figures |
| Venice lagoon swarm (subCULTron) | not checked | text now says "the waters of a lagoon" |
| millstone governors before Watt | Wikipedia says so (with a citation-needed mark); Mayr (1970) in the notes | kept |

Era words: no text calls its own technology by an era name. Tree claims: every "it leads to <technology>" ending
removed from the seven technology Strategy texts (generator no longer appends the plan's dependents); pedia
capitals that read as technology names of non-prerequisites made lower case ("machinery and waterwheels", "steam
power and the calculus", "machine tools and early computers", "industrial robots", "nanorobotics"); the remaining
named links are true AND / dependent links of the final plan (Photolithography -> MEMS is replaced by plain words,
In-Space Assembly -> Self-Repairing Machines, Robotics after Feedback Control).

## 4. Engine sense, art

Space caps (validator R11-SPACE, 0 findings): Construction Swarm Yard 12 production / 8 commerce / one percent (3);
Servicing Depot 12 production / 10 gold / maintenance -5 (was -10, refused by R9-E7). Ratings 1/1/1/1, 66, hurry
10000. No food, no population. Art briefs: every id has a one-line look; the two space buildings differ (lattice truss
with crawling robots / ring hangar with an arm). The art row of the dropped technology's icon is gone.

## 5. Open

- Coordinator: `bForceNoPrereqScaling` - round 8's capstones do NOT have it as a rule (19 of 20 scale); I set it as
  decision 13's stated purpose asks. If the coordinator wants the round-8 majority form, it is one line in `gen_rr.py`.
- Mobile Machine Shop 1700 vs its upgrade target 1654 (house cost rule).
- Final state (after the capstone trim, on the final files): `validate_r11.py` ERRORS 0 WARNINGS 0, `verify_rr.py`
  ERRORS 0 WARNINGS 0, `names_r11.py` 0 clashes.
