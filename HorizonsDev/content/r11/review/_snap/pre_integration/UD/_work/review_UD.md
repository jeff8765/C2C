# Batch UD - review (r11-rev-u2, 2026-11-28)

Brief: `content\r11\REVIEW_BRIEF_R11.md`. `content\r11\TECH_PLAN_R11.final` did NOT exist during this review; columns are
on `content\r11\weave\grid_after.tsv` (5:23). Section 6 says what to re-run after the plan.

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `validate_r11.py staging\UD` | ERRORS: 0 WARNINGS: 0 | ERRORS: 0 WARNINGS: 6 (R11-F4: the six WN builds, section 2.2 - expected) |
| `names_r11.py --batch UD` | 0 clashes | 0 clashes |
| `_work\verify_ud.py` | 0 errors, 2 warnings (the two plan deviations, notes 3) | the same |
| `_work\role_scan_ud.py` | 54 edges, 0 faults (no window test) | 54 edges, 0 faults, **0 windows under 8 columns** |

A plain re-run of `gen_ud.py` before any change gave byte-identical XML.

## 2. Changes (through `gen_ud.py` and `role_scan_ud.py`)

1. **8-column rule** - `role_scan_ud.py` now prints a window section on the round-11 grid (the engine's recursive
   hiding rule, `CvCity::allUpgradesAvailable`, CvCity.cpp 2026-2131) for all 25 new units and for every live line
   end that gets its first target here, and counts windows under 8 in RESULT. Today: all pass; the tightest are
   Mobile Point Defence 126 -> ACV SAM 134 (8) and Autoloading Howitzer 125 -> NLOS Cannon 133 (8), then Expeditionary
   Marines 10, Body-Armored Infantry / Mine-Protected Vehicle / Drone Recon Team / Police Air Support 11. Live first
   targets: Astronautic Technician 109 -> 125 (16), Wildlife Capture Team 106 -> 123 (17). No change was needed.
2. **WN builds** (`staging\WN` is staged; its notes ask for them): the Tunnel Boring Crew, a full copy of the Modern
   Era Worker, now carries WN's six land builds (BUILD_HZ_SUMMER_PASTURE, _CATTLE_RANCH, _TUNTIAN, _POLDER,
   _VILLAGE_TANK, _SALTPETRE_BEDS), exactly the list WN merges onto every live BUILD_FARM carrier
   (`WN_LAND_BUILDS` in `gen_ud.py`). The Combat Engineer Vehicle (a Bulldozer copy, no farm build) gets none - WN's
   notes say the same. Consequence: validator R11-F4 x 6 (a cross-batch Type): **UD and WN must be installed and
   removed together** (coordinator).
3. **Texts** (spot check of ten, section 4): Kevlar sentence corrected (Kwolek did not make "the first aramid" - Nomex
   is older; now "discovered the polymer from which Kevlar is spun"); Zubr "of 1988" -> "of the late 1980s"; Morris
   worm: "perhaps a tenth" and "within days" removed; Kenya ivory burn: tonnage and place removed; Archer "in service
   from 2016"; Raven: the stall landing and "about an hour" replaced; Police air unit: the year 1929 removed.

## 3. Upgrade edges - the middle steps

UD inserts 24 middle steps into live lines. Every live source keeps its old targets (lists unite), so by the engine
rule a source is hidden only when ALL its targets are available - never earlier than today (`role_scan_ud.py`: "same"
or "later" for all 27 merge sources). Gate check of six edges done by hand against the XML (live entries as the game
merges them, staged entries):

| edge | result |
|---|---|
| Astronautic Technician -> Avionics Technicians (its first target) | identical gates (jet engines; diskettes or flash memory; jet-engine factory or military-industrial complex; firearms, tools, computers, parts) - a normal upgrade, hidden from 125 |
| Wildlife Capture Team -> Anti-Poaching Rangers (first target) | identical (pharmaceuticals) |
| Modern Imperial Guard -> Close Protection Detail | identical (ammunition, Palace, Monarchy civic, 1 per player) |
| Mountain Infantry (pack, UA) -> Body-Armored Infantry | identical (ammunition, firearms) |
| Long-Range Patrol (pack, MC) -> Drone Reconnaissance Team | identical (automobiles; petroleum or biofuel) |
| Modern APC -> Mine-Protected Vehicle | identical (none) |

The author's per-edge gate lines (notes 4) agree with what I read. Avionics -> Service Droid and Combat Controllers
keeping High Tech Sniper are accepted deviations (decision 10).

## 4. Facts - spot check of ten pedias (19 of 25 had no second source)

Sources: factfetch reports 61 and 62 (Wikipedia pages fetched for this review) and 56.

| slot | claim | result |
|---|---|---|
| UD13 | MIL-STD-1553 1973, USAF, F-16 first | confirmed |
| UD16 | Penkovsky, GRU colonel, joint CIA-MI6 handlers 1961-62, arrested October 1962, executed 1963 | confirmed |
| UD17 | RICO 1970 (Organized Crime Control Act); FATF 1989 on the G7's initiative | confirmed |
| UD18 | M728 CEV 1965: dozer blade, A-frame crane, 165 mm demolition gun | confirmed |
| UD11 | SR.N1 Channel crossing 25 July 1959 confirmed; Zubr "1988" contradicted (page: first group in service 1986) | year removed |
| UD23 | worm 2 November 1988 confirmed; "a tenth of computers" disputed (Graham's guess vs Stoll); DARPA-funded CERT at Carnegie Mellon confirmed, no date | share and "within days" removed |
| UD24 | eleven TBMs, service tunnels met 1 December 1990 (ceremonial link-up), opened 1994; Gotthard 57 km, June 2016, longest | confirmed |
| UD19 | elephants 1.3 million (1979) -> 600,000 (1989), CITES October 1989 confirmed; Kenya's 12 t burn not on the page read | detail removed |
| UD22 | PzH 2000 in service 1998, 3 rounds in 9 s ("about ten seconds" kept); Archer first delivered 2013, in service 2016 | "in service from 2016" |
| UD12 | Raven about 1.9 kg, hand-launched, May 2003; landing is an automatic descent (page), endurance 60-90 min | wording changed |
| UD25 | National Police Air Service 1 October 2012 confirmed; NYPD aviation unit formed December 1918 (page) vs 1929 (plan) | year removed |
| UD04 | Mauser T-Gewehr 1918, 13.2 mm "often simply called 13 mm" | kept |

Not re-fetched, consistent with my reference knowledge: UD06 AGS-17 1971, UD10 Buffel / Casspir and MRAP 2007, UD14
Secret Service 1865 / 1901 / 1963, UD15 DARPA EHPA 2001 / BLEEX 2004, UD20 MEU about 2,200, UD21 1st Cavalry 1965 /
V-22 2007. Living persons: none named (the worm's author is described, not named; Kwolek d. 2014). Weapons and crime
texts read as museum labels (thermobaric text names the legal debate, no technique).

## 5. Bench test items (merge entries into EARLIER PACK units - never tried in the game)

Each restates only `FormationType FORMATION_TYPE_DEFAULT` (the default, so `copyNonDefaults` keeps the live value); none
of the three has `CivilizationNames`, `ExtraHoverText`, `iAttackCombatModifier` or `iDefenseCombatModifier`.
- B5 `UNIT_HZ_MOUNTAIN_INFANTRY` (UA) gains Body-Armored Infantry: check it keeps FORMATION_TYPE_RANGED and its old
  targets.
- B6 `UNIT_HZ_LONG_RANGE_PATROL` (MC) gains Drone Reconnaissance Team: keeps its old targets (Unmanned Trike line).
- B7 `UNIT_HZ_WILDLIFE_CAPTURE_TEAM` (MC) gains Anti-Poaching Rangers (its first target).
- B8 the six WN land builds appear on the Tunnel Boring Crew (with WN installed) and its automated workers use them.

## 6. Open / to re-run after `TECH_PLAN_R11.final`

- Re-run `gen_ud.py`, `diff_ud.py`, `role_scan_ud.py` (RESULT must keep `0 windows under 8 columns`), `verify_ud.py`,
  `validate_r11.py`, `names_r11.py`. The two 8-column windows (Mobile Point Defence, Autoloading Howitzer) are the first
  to break if the architect moves a column.
- Coordinator: UD <-> WN install coupling (section 2.2). The Close Protection Detail keeps the imperial-guard line's
  Monarchy civic gate although its pedia tells the Secret Service story - a line rule, not changed.
