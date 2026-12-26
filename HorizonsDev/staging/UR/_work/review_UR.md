# Batch UR - review (r11-rev-u2, 2026-11-28)

Brief: `content\r11\REVIEW_BRIEF_R11.md`. `content\r11\TECH_PLAN_R11.final` did NOT exist during this review: columns
below are on `content\r11\weave\grid_after.tsv` as it stood (5:23). Everything that depends on cells must be re-run
after the plan is final (section 6).

## 1. Rebuild and re-check

| check | before | after |
|---|---|---|
| `validate_r11.py staging\UR` | ERRORS: 0 WARNINGS: 0 | ERRORS: 0 WARNINGS: 6 (R11-F4: WN's two sea builds on three work boats, change 4) |
| `names_r11.py --batch UR` | 0 clashes | 0 clashes |
| `_work\verify_ur.py` | 0 errors, 0 warnings | 0 errors, 0 warnings |
| `_work\role_scan_ur.py` | 52 edges, 0 faults (no window test) | 51 edges, 0 faults, **0 windows under 8 columns** |

A plain re-run of `gen_ur.py` before any change gave byte-identical XML (only `units_UR.tsv` columns moved with the
grid: Heavy Frigate 70 -> 71, Railgun Battleship 142 -> 140, Drone Carrier 143 -> 141). No PROVISIONAL line except the
two the author named (Bucket Dredger, Platform Supply Vessel: their draft techs are not in the plan yet).

## 2. Changes (all through `gen_ur.py`, `role_scan_ur.py`, `verify_ur.py`)

1. **8-column rule (DECISIONS_R11 10, last ruling)** - windows on the round-11 grid (trainable column -> column at
   which all upgrade targets are available, the engine's recursive rule `CvCity::allUpgradesAvailable`, CvCity.cpp
   2026-2131, read):
   - Urinatores on the preferred TECH_HZ_ARTIFICIAL_HARBORS x45 had 4 columns before Workboat (Middle Ages) x49. The
     preference rule in `resolve_techs()` now also demands an 8-column window (`MIN_WINDOW`), so the unit falls back
     to the plan's live tech TECH_WATERPROOF_CONCRETE x41: window 8.
   - Screw Ship of the Line on TECH_SCREW_PROPELLER x80 had 7 columns before the Pre-Dreadnought x87: re-timed to the
     live TECH_STEAM_POWER x79 (window 8; the Napoleon of 1850 is a steam-power ship, the pedia does not name a tech).
   - Live line ends that get their FIRST target from this batch were checked too (the rule's intent: a unit hidden
     after a few columns): the Recon Drone x123 would be hidden at x129 by the High-Altitude Pseudo-Satellite (6) -
     HAPS re-timed from TECH_HZ_GRID_STORAGE x129 to the live TECH_AUTONOMOUS_VEHICLES x131 (Recon Drone 8, HAPS 9
     before the Scramjet Reconnaissance Drone x140); the Precision Attack Missile x134 would be hidden at x140 by the
     Hypersonic Glide Missile (6) - that merge edge is WITHDRAWN (`drop_from`; the PAM stays a line end as today, the
     HGM has no source; `verify_ur.py` knows the withdrawal). Merge entries 29 -> 28, edges 52 -> 51.
   - `role_scan_ur.py` now prints `WINDOW n < 8` per new unit and per newly hidden live source and counts them in
     RESULT, so the re-run on the final plan catches any window the architect's moves break.
   All windows now: Pentekonter 18, Urinatores 8, Wa'a Kaulua 17, Wokou 13, Heavy Frigate 12, Screw Ship 8, Commerce
   Raider 20, Bucket Dredger 21, Destroyer Tender 20, Missile Boat 10, Oceanographic 16, PSV 22, LHD 27, Missile
   Battlecruiser 28, Railgun 19, Cruise Missile Sub 19, EM Carrier 18, Drone Carrier 14, Loyal Wingman 9, LRS Bomber
   17, Combat Drone 23, HAPS 9, Cruise Missile 13; the others are line ends. Live sources newly hidden: CG Cutter 22,
   Recon Drone 8, UAV 11, Fusion Destroyer / Unmanned Destroyer 17 / 21, Fusion Submarine 14, Fusion Transport 16,
   Boost-Glide Bomber 13.
2. **Support ships - leftover people-healing tag removed.** Both ships (hospital-ship clones) still carried the
   sub-combat `UNITCOMBAT_HEALTH_CARE`, which qualifies the Medic, Disease Control and Build-Up Disease Control
   promotion lines (`CIV4PromotionLineInfos.xml` 433-439, 1542, 2104) - people healing and disease work. Dropped on
   both. Everything else was already clean: `HealUnitCombatTypes` only `HEALS_AS_NAVAL`, no `PropertyManipulators`, no
   hospital gate, no `PROPERTY_CONTROL_SEA`. Kept on purpose: `UNITCOMBAT_HEALS_NAVAL` (it qualifies
   `PROMOTIONLINE_REPAIR_NAVAL`, the right line for a repair ship; only the two live hospital ships have it),
   `UNITCOMBAT_HEALS_AS_PEOPLE` (how the ship itself is healed - every live warship has it, e.g. UNIT_DESTROYER),
   `DomainCargo DOMAIN_LAND` with no `iCargo` (inert, verbatim from the clone). Pedias describe repair / supply only.
3. **Texts.** Pentekonter: the date of Alalia is no longer attributed to Herodotus (he gives none). Heavy Frigate:
   "The three largest, designed by Joshua Humphreys". Drone Carrier: "purpose-built drone carriers were laid down" ->
   "designs for purpose-built drone carriers were drawn up" (not confirmable). Transatmospheric Strike Craft: the
   1986 State of the Union "called for a new Orient Express" (the page does not say it named NASP); cancellation 1993
   confirmed (factfetch report 56: Wikipedia "Rockwell X-30": "terminated ... in 1993"). Glomar Challenger launched
   23 March 1968, active duty ended November 1983 (report 56) - text consistent.

4. **WN sea builds.** Batch WN (staged; `staging\WN\notes_WN.md` "Request to other batches' reviewers") merges its sea
   builds BUILD_HZ_BREAKWATER and BUILD_HZ_HYDROPHONE_ARRAY onto every live carrier of BUILD_HZ_FISH_WEIR; UR's three
   work boats (Urinatores, Bucket Dredger, Platform Supply Vessel) are full copies that carry the Fish Weir, so the
   generator now adds the two builds to every UR unit that has it. Validator: R11-F4 x 6 warnings (cross-batch Type) -
   **UR and WN must be installed and removed together** (coordinator). Validator after: ERRORS 0, WARNINGS 6.

## 3. Gate check of six edges against the XML (read with a gate printer over the merged live XML + staged XML)

| edge | source gates | target gates | verdict |
|---|---|---|---|
| Survey Ship -> Oceanographic Research Ship | coal; iron or steel wares; Shipwright | steel wares; petroleum; Shipwright | target has extra gates: source hidden later / never where they are missing - as the author's note says |
| Recon Drone -> HAPS | unmanned aircraft; petroleum or biofuel; Secret Army Base; aluminium (TrainCondition) | the same minus the fuel | target available wherever the source is: Recon Drone hidden from x131 (window 8) |
| Privateer -> Commerce Raider | bronze or iron wares; Shipwright; civics | coal; iron or steel wares; Shipwright; same civics | extra gate on the target, as noted |
| Lapita Canoe -> Wa'a Kaulua | BONUS_HZ_LAPITA; Canoe Builder; ocean impassable | identical | normal upgrade. Both cannot enter ocean (the clone's rule and that of every pre-Caravel ship) - noted, not changed |
| Boost-Glide Bomber -> Transatmospheric Strike Craft | aluminium; aircraft + computers | identical | normal upgrade |
| Coast Guard Cutter -> Offshore Patrol Vessel | steel wares; petroleum | identical | normal upgrade (Cutter hidden from x121, window 22) |

## 4. Bench test items (DECISIONS_R11 10: "the four UR merge edges into earlier pack units are a bench test item")

Never tried in the game: a `zDepend_Horizons_UR_...` merge entry onto a unit defined in another PACK file of the same
folder. Each entry restates only `FormationType FORMATION_TYPE_DEFAULT` (the default, so `copyNonDefaults` keeps the
live value); none of the four has `CivilizationNames`, `ExtraHoverText`, `iAttackCombatModifier` or
`iDefenseCombatModifier` (read in their staged / installed files), so nothing else needed restating.
- B1 `UNIT_HZ_LAPITA_CANOE` (WC) gains Wa'a Kaulua; check it keeps FORMATION_TYPE_MACHINE, its old target Caravel and
  its Lapita gate.
- B2 `UNIT_HZ_MOTOR_TORPEDO_BOAT` (MC) gains Missile Boat; keeps MACHINE and its Stealth Destroyer target.
- B3 `UNIT_HZ_SURVEY_SHIP` (MC) gains Oceanographic Research Ship; keeps MACHINE and its old targets.
- B4 `UNIT_HZ_BOOST_GLIDE_BOMBER` (MD) gains Transatmospheric Strike Craft (its first target); keeps MACHINE and its
  Help text.
Test: in the pedia / upgrade panel each unit shows both old and new targets; formation unchanged.

## 5. Facts

`factcheck_UR.md` was read in full. Re-checked here: NASP and Glomar Challenger (above). All other "from memory"
facts match my own reference knowledge (Napoleon 1850 / Agamemnon 1852, Alabama 1862-1864 and Geneva 1872, Melville at
Queenstown May 1917, Kirov 1980, Ohio SSGN 154 Tomahawks, Ford 22 July 2017, X-47B 14 May / 10 July 2013, Trieste 23
January 1960, Fendouzhe 10,909 m 10 November 2020, XQ-58A March 2019, MQ-28 February 2021, B-21 10 November 2023,
UNCLOS 1982 / 1994); none is disputed in the text. Living persons: none named (Don Walsh d. 2023, Piailug d. 2010).
No brand or living company is an item name.

## 6. Open / to re-run after `TECH_PLAN_R11.final`

- Re-run `gen_ur.py`, `diff_ur.py`, `role_scan_ur.py` (RESULT must keep `0 windows under 8 columns`), `verify_ur.py`,
  the validator and `names_r11.py`. The preference test (Urinatores, Bucket Dredger, PSV) is re-done by the generator
  with the window rule; the two re-timings (Screw Ship -> Steam Power, HAPS -> Autonomous Vehicles) and the PAM
  withdrawal are fixed in the generator and must be re-judged if the final grid moves those columns.
- The four bench items of section 4.
- Not changed, for the coordinator if wanted: early ships cannot enter ocean (live rule); the Destroyer Tender at x101
  comes before the Hospital Ship II (author's note 7.4).
