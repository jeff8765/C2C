# Round 11 "Grandeur" - integration pass

Integration engineer `r11-integrate`, 2026-11-28 (run ids are local clock times of this PC). Brief: the coordinator's integration list (DECISIONS_R11
19, 21, 22, 23, 25, 26, 27). Items are written as they are done; a stop leaves a true record.

## 0. Summary (written after the final run, item 12)

**The 58 staged batches are regenerated on the final plan and consistent.** Final run of `run_all_r11.py` (run
20261128-162955; `INTEGRATION_STATE_R11.tsv`, copy `_runs\INTEGRATION_STATE_R11.final.tsv`): all 58 generators exit 0;
**validator ERRORS 0 in all 58 batches** (147 warnings in all, the batches' known ones); verifiers and role scans clean
in all 58; names 0 clashes in 57 (LG: 13 text fragments, below); **no PROVISIONAL line** (the FALLBACK lines of IB IC IE
WN are those generators' documented final fallbacks).

**The round as it stands** (`review\counts_r11.py`, new entries only):
- technologies 202 (Ancient 6, Classical 15, Medieval 30, Renaissance 31, Industrial 35, Atomic 39, Information 16,
  Nanotech 11, Transhuman 17, Stellar 2); weave emit 0 rejections, verify 55 checks 0 FAILED
- buildings 572: World Wonders 235 (214 Earth, 21 space); National Wonders 54 (30 capstones, 20 other Earth, 4 space);
  ordinary 274 (211 Earth, 63 space); 9 corporation headquarters
- units 180 (UB 20, UC 13, UD 25, UE 18, UM 32, UR 32, threads 31, JC executives 9); 154 unit merge entries
- promotions 58 (30 traditions, 28 role-line promotions)
- civics 65: new categories Family 11, Urbanism 11, Doctrine 11; 32 in live categories (Language 4 new rungs, Power 3,
  Government / Rule / Economy / Society / Military / Religion / Immigration / Workforce / Foreign / Justice 2 each,
  Currency / Welfare / Agriculture / Garbage / Purpose 1 each)
- stories 60 (paced by LG; plus LG's pulse and surveyors' triggers); projects 26; corporations 9; map resources 14;
  improvements 9 (9 builds); re-homes of live content 33 (all SAFE, item 8); language ladder exactly decision 22's

**What this pass changed** (through generators; no Type and no picture id changed; `snap_r11.py diff pre_integration`:
35 batches with changed files):
- 25 capstones raised to decision 23's rule - **ratio before 0.25-1.04, after 0.97-1.04** (item 2).
- Condottieri **restored** (RW, Banking x55, window 8); Mechanized Corps **not** restored (no honest technology before
  the first tank); Geodesic Mission **dropped** (RZ); WN's land builds added to UB's Corvee Labourers and UC's Steam
  Shovel Crew (item 3). Traditions: Quantum re-targeted to armour + aircraft (+1 sight); Dome widened to explorers /
  recon (+1 sight) so its Industrial capstone city can use it (item 4).
- RD: no growth percent on its two space buildings (Gamete Bank +1 health); RD 2 -> 0 errors (item 6). LG: the
  surveyors' question comes while at least one WM resource is missing; tests R11a / R11b; Q13 rewritten (item 7).
- Re-homes withdrawn: National Citizens' Assembly (d -16), Mail Order Catalogue (d +12), RepRap Project (live wonder
  d +20) (item 8). `tools\language_ladder.py` v2 Codified 34/35, proved on a copy (item 9). Four technology flavour
  lists completed (LQ, LF) (item 10).
- Re-running on the final plan also moved, by the generators' own rules: PF's Tallinn Song Festival Grounds to
  Self-Determination (iCost 8850 -> 10110), a UR unit's PrereqTech / ObsoleteTech to Offshore Engineering, WN's
  Hydrophone Array to the fallback Language Models (x137) and its Rodwell to Lunar Manufacturing.

**Not clean, and why**
- LG names: 13 exact matches of `names_r11.py` - the twelve `HZ_LG_THREAD_<W>` thread titles ("the Forge", "the Arena",
  "the Mine" ...) and the button "Not now." - text fragments of LG's messages, not item names (the validator's R11-NAME
  does not count them); accepted as false positives of the names tool, for the coordinator to confirm.
- Pictures (item 11): 15 MISSING (WM's 14 resource glyphs - no `glyphs_r11_wm.py` - and LG's `hz_lg_surveyors`); 1
  REPAINT (`hz_promo_tradition_quantum`, its brief changed); 2 painted but unrequested (`hz_mechanized_corps`,
  `hz_civic_interspecies_accord`); the other 1,519 requested ids are painted.
- RO Revenue Cutter -> Coast Guard Cutter drops the Frigate clone's assault / settler-sea AIs (new unit; the live
  Frigate line keeps both) - accepted. KZ's ladder warning lasts until install step L2 (item 10).

**What the bench must look at because of these changes**
1. Capstones: the raised `GlobalBuildingExtraCommerces` (+2 to +4 per prerequisite building type, on every copy
   empire-wide) on the buildings' commerce; the AI's interest; no runaway in a 160-city empire.
2. Condottieri at Banking (horses + iron wares) and hidden at Matchlock; WN builds on the Corvee Labourers / Steam
   Shovel Crew.
3. The Quantum and Dome traditions on tanks / aircraft / recon units trained in those capstone cities.
4. LG: the question on a map where one or two WM resources are still missing (review_LG.md B3 with the new gate).
5. The "Grandeur 8" guide page after L2 + assembly: every language rung rising.
6. Spaceborn Creche / Habitat Gamete Bank in an orbital city: no growth line.

**Decisions for the coordinator**: (a) Mechanized Corps - leave out, or give it a later upgrade target (Modern Armor)
so that a formation at Armored Vehicles x99 gets 8 columns; (b) LG's 13 name matches as false positives; (c) a painter
for WM's 14 glyphs and LG's surveyors' picture, a repaint of the Quantum tradition; (d) the Hydrophone Array's
fallback home Language Models - keep, or move it to a sea technology.

## Item 0 - before the first write (2026-11-28)

- Snapshot of every text file (xml tsv py md json txt) of the 58 staged round-11 batches BEFORE anything was re-run:
  `content\r11\review\_snap\pre_integration\` (837 files, 13 MB; tool `content\r11\review\snap_r11.py take | diff`).
  `snap_r11.py diff pre_integration` lists what this pass changed, batch by batch.

## Item 1 - baseline (run 20261128-143526) - DONE

Script `content\r11\review\run_all_r11.py` (`--start`, then the same command without it continues; `--budget S`;
`--redo-timeouts`; `--status`). For every registry batch in order: its generator (KZ: `tools\gen_kz.py`), then
`names_r11.py --batch`, `validate_r11.py staging\<B>`, the role scan (UB UC UD UE UR) and the batch's verifier (LG:
`review_tests_lg.py` + `test_gen_lg.py`), each with a timeout (validator 900 s, others 300 s). Generators run one
after the other in registry order; the read-only checks of finished batches run on 3 workers (6 workers with the
seven painters busy pushed validators past 480 s - redone). One row per batch: `INTEGRATION_STATE_R11.tsv`, full
logs `review\_runs\<B>.<step>.log`; the baseline table is kept as `_runs\INTEGRATION_STATE_R11.baseline.tsv`.

Baseline (run 20261128-143526, all 58 generators exit 0):
- **Validator: 57 of 58 at ERRORS 0.** Not: **RD ERRORS 2** = R11-SPACE R9-E8 growth percent on the Spaceborn Creche and
  the Habitat Gamete Bank (decision 25 - item 6). The tools engineer's pre-review table had 23 batches with errors; the
  thread reviews cleared all others.
- **Names: 57 of 58 at 0 clashes.** LG: 13 exact matches, all text fragments, not item names: the twelve
  `HZ_LG_THREAD_<W>` thread titles of the Ages-of-Glory messages ("the Arch", "the Forge", "the Mine" ... = the
  titles of round 7/8/11 threads, which equal a live Type's name without "the") and the surveyors' button "Not now."
  (same words as BA's button). The validator's R11-NAME does not count them (LG ERRORS 0). Accepted as false positives
  of the names tool (they cannot be renamed: they ARE the threads' titles); listed for the coordinator.
- **Verifiers**: clean except (a) UB UC UE UR "role scan older than the staged XML" - my first run ran the verifier
  before the role scan; the order is fixed (role scan, then verifier); (b) LG's two proofs need arguments - fixed in
  the script; (c) LA's capstone line (its verifier had been switched to decision 23 while its check was queued).
- **PROVISIONAL / FALLBACK lines**: UE (Swarm Builders, Outer Planet Expedition Ship) and UR (Bucket Dredger) print
  "preferred TECH_HZ_x not in TECH_PLAN_R11 - live ... kept (PROVISIONAL)" for technologies decision 18 dropped - a
  final fallback with a stale label (fixed in item 3); FALLBACK lines in IB IC IE WN are the generators' own
  documented fallbacks on the final plan (civic window / dropped technology), not provisional states.

## Item 2 - capstones, one rule for all thirty (decision 23) - DONE

Script `content\r11\review\capstones_r11.py` (`--tsv` writes `CAPSTONES_R11.tsv`). Model and table, imported read-only:
`tools\wonder_rebalance.py` **`value(k, era_index)`** (the yield-equivalent model; `ERAS`, `era_index()`, `load_game()` for
live technologies' eras and live costs) and **`tools\capstone_plan.py` `FACTOR` (1.5)**; the era value per 1,000 hammers is
the table `capstone_plan.plan()` reads, **`content\balance\era_targets.tsv` column `core_median`** (Renaissance 4.07,
Industrial 5.63, Atomic 5.24, Medieval 6.71). Era of a round-11 technology from `TECH_PLAN_R11.tsv` (STELLAR =
C2C_ERA_GALACTIC). Investment = own iCost + stated `iNumBuildingNeeded` x each prerequisite's iCost (staged XML).
Every capstone: `bForceNoPrereqScaling` 1, no `ObsoleteTech` (the script checks both - none flagged); coastal (`bWater`):
RO, RN, LB, LA (RN and LB as decision 19 asks).

Before: 25 of 30 were 0.25-0.59 x the target (the reviewers' own-cost reading); RK RO RD RA RT already used the full
reading (1.00-1.04, unchanged). After: **all thirty 0.97-1.04 x target**. Changed through the 25 generators: the
strengthening lines (`GlobalBuildingExtraCommerces`, at most +4 per commerce per building) raised; where those alone
could not land inside 5 percent, one small own line (RP military production 15 -> 35 percent; RH education 1 -> 12; RC
tourism 4; RG education 4 -> 14; RU own gold 1 -> 4; RE tourism 5 -> 20; RL education 12; RY a third Engineer slot; RZ
+1 culture on the Mural Quadrant line; RV own culture 5 -> 7; LQ own research 2 -> 1; LA own research 2 -> 3). Each
generator carries an `integration r11 (DECISIONS_R11 23)` comment with the arithmetic; `summary` strings updated.
Verifiers that encoded the narrower reading now use ONE helper, `content\r11\review\caprule_r11.py` (investment from
the staged XML, 5 percent window): RW RP RH RC RF RM RG RB RU RJ RE RL RY RN RZ RX RR RV RQ LB LF LQ LE LM LA
(copies `verify_<b>.py.pre_integration` for the scripted ones). RK RO RD RA RT already computed the full investment:
unchanged. Every one of the 25 verifiers re-run: ERRORS 0 / 0 problems (warnings as before).

| capstone | batch | technology (era) | investment | before | target | after | ratio |
|---|---|---|---|---|---|---|---|
| SWORD | RW | GENERAL_STAFF (Industrial) | 4430 | 14.7 | 37.4 | 38.7 | 1.03 |
| POWDER | RP | WAR_ROCKETS (Renaissance) | 3480 | 7.3 | 21.2 | 20.9 | 0.99 |
| SADDLE | RH | VETERINARY_SCHOOLS (Renaissance) | 3480 | 7.1 | 21.2 | 21.1 | 0.99 |
| CROWN | RC | COURT_SOCIETY (Renaissance) | 2480 | 7.2 | 15.1 | 15.1 | 1.00 |
| FORUM | RF | MASS_PETITIONS (Renaissance) | 3480 | 7.2 | 21.2 | 21.6 | 1.02 |
| TREK | RM | GUEST_WORK (Atomic) | 7500 | 27.0 | 59.0 | 58.2 | 0.99 |
| GUILD | RG | SCIENTIFIC_MANAGEMENT (Industrial) | 4640 | 14.8 | 39.2 | 38.8 | 0.99 |
| BAZAAR | RB | DEPARTMENT_STORES (Industrial) | 5080 | 15.0 | 42.9 | 43.8 | 1.02 |
| COURIER | RU | POSTAL_REFORM (Industrial) | 3260 | 14.7 | 27.5 | 26.7 | 0.97 |
| JEWEL | RJ | ROYAL_MANUFACTORIES (Renaissance) | 2320 | 7.4 | 14.2 | 14.6 | 1.03 |
| KILN | RK | TECHNICAL_CERAMICS (Atomic) | 5266 | 42.8 | 41.4 | 42.8 | 1.03 |
| HARBOR | RO | ENCLOSED_DOCKS (Renaissance) | 2880 | 18.3 | 17.6 | 18.3 | 1.04 |
| CRADLE | RD | CHILD_PROTECTION (Industrial) | 4046 | 34.8 | 34.2 | 34.8 | 1.02 |
| ALMS | RA | WELFARE_STATE (Atomic) | 7110 | 56.0 | 55.9 | 56.0 | 1.00 |
| TOMB | RT | GARDEN_CEMETERIES (Renaissance) | 4320 | 26.9 | 26.4 | 26.9 | 1.02 |
| FEAST | RE | CARNIVAL_SEASON (Medieval) | 2480 | 7.9 | 25.0 | 24.4 | 0.98 |
| TONGUE | RL | DECIPHERMENT (Renaissance) | 2710 | 7.2 | 16.5 | 16.6 | 1.00 |
| STREET | RY | GARDEN_CITIES (Industrial) | 5220 | 15.0 | 44.1 | 44.1 | 1.00 |
| NET | RN | FISH_HATCHERIES (Industrial) | 3860 | 14.4 | 32.6 | 32.4 | 0.99 |
| DOME | RZ | ASTROPHOTOGRAPHY (Industrial) | 2986 | 15.0 | 25.2 | 24.6 | 0.98 |
| HELIX | RX | MENDELIAN_INHERITANCE (Industrial) | 5220 | 15.0 | 44.1 | 45.0 | 1.02 |
| GEAR | RR | FEEDBACK_CONTROL (Industrial) | 3060 | 15.0 | 25.8 | 27.0 | 1.04 |
| SCREEN | RV | DOCUMENTARY_FILM (Industrial) | 4470 | 14.7 | 37.7 | 37.5 | 0.99 |
| QUEST | RQ | POLAR_EXPLORATION (Industrial) | 5220 | 15.0 | 44.1 | 45.0 | 1.02 |
| BEACON | LB | ARC_LIGHTING (Industrial) | 6380 | 15.2 | 53.9 | 53.6 | 0.99 |
| FROST | LF | GAS_LIQUEFACTION (Industrial) | 6765 | 14.4 | 57.1 | 57.6 | 1.01 |
| QUANTUM | LQ | FIELD_THEORY (Industrial) | 4430 | 15.1 | 37.4 | 38.1 | 1.02 |
| LEDGER | LE | NATIONAL_ACCOUNTS (Atomic) | 6100 | 27.6 | 47.9 | 49.2 | 1.03 |
| MIRROR | LM | PHYSICAL_CULTURE (Industrial) | 5080 | 14.4 | 42.9 | 43.2 | 1.01 |
| FATHOM | LA | SUBMARINE_CABLES (Industrial) | 5220 | 14.8 | 44.1 | 43.4 | 0.98 |

## Item 3 - the units of the whole round together - DONE

Script `content\r11\review\units_r11.py` -> `content\r11\review\UNITS_R11.txt` (read-only). Units: every UnitInfo of
every registry batch's `Horizons_<B>_CIV4UnitInfos.xml` (own tags); merge edges: every batch's
`zDepend_Horizons_<B>_CIV4UnitInfos.xml`; live units and graph: the units planner's snapshot (`units\_work\common.py`,
`live_units.pkl`); columns: the final grid `weave\grid_after.tsv` (through `staging\UB\_work\cols_ub.py`). The hiding
model and the role helpers are the batch scans' own (`role_scan_ub.py`'s `roles` / `lost` / `gates` executed from its
source; `CvCity.cpp` 2301 allUpgradesAvailable, recursive, per map category). ONE run over all 180 round-11 units of 20
batches together (UB UC UD UE UM UR + the thread batches + JC's executives), 233 edges (117 merge entries).

Changes made for this item (all through generators):
- **Decision 27 - Condottieri RESTORED** (`gen_rw.py`, the review's definition kept in `UNIT_SPEC`): re-timed from Free
  Companies (x58, window 5) to the live **TECH_BANKING** (x55; AND TECH_ARMORED_CAVALRY x54, the Knight's own
  technology) -> trainable x55, hidden at x63 when the Cuirassier (Matchlock) arrives: **window 8**. History: the condotta
  was a money contract; the city republics that hired the companies paid them through their banks and treasuries
  (Florence and Hawkwood; the Medici behind Francesco Sforza) - the age of the companies (about 1350-1494) is the age
  of the Italian banking houses. The Condotta Office stays on Free Companies. Its picture `hz_condottieri` is already
  painted (`art\icons_r11_rw.py`); the art row is back in `art_RW.tsv` (item 11). RW: 1 unit, verify 0 errors.
- **Decision 27 - Mechanized Corps NOT restored (cannot be re-timed honestly).** Its target, the Main Battle Tank
  (Advanced Rocketry), arrives at x106, so it would need a technology at x98 or earlier. Every tank of the game opens at
  x99 or later (Armored Vehicles x99: the Early Tank and the Armored Car; Mechanized Warfare x100: Light Tank, Tank).
  The Soviet mechanized corps of 1932 were formations of several hundred tanks; placing them on Communism / Advanced
  Metallurgy / Automatic Weapons (x98) would put a tank formation before the first tank. Options for the coordinator
  (not taken): (a) give it a later target than the Main Battle Tank (Modern Armor), which changes the line rather than
  the timing; (b) leave it out (current). Line Infantry stays dropped (decision 27).
- **Decision 26 - Geodesic Mission DROPPED** (`gen_rz.py`: kept as `DROPPED_UNITS`; its XML, art define, texts and art
  row are gone; `verify_rz.py` now accepts 1-3 units). RZ keeps the Eclipse Expedition (x93 -> Long-Range Patrol x101,
  window 8). RL's Epigraphic Expedition is now the only Survey Party copy at x75.
- **Decision 15 - WN builds.** Confirmed per listed unit (the WN build technologies' columns against the unit's last
  trainable column): UD Tunnel Boring Crew 6 of 6, RG Fabri, RY Candangos, UE Swarm Builders / Utility Fog Crew /
  Nanofactory Crew (every reachable land build), RN Gaditan Hippos / Steam Trawler, UR Urinatores / Bucket Dredger /
  Platform Supply Vessel (the sea builds they can reach), UD Combat Engineer Vehicle none - all as decision 15 lists.
  Two were MISSING and are added through their generators: **UB Corvee Labourers** (x33-82) Village Tank, Summer
  Pasture, Tuntian, Saltpetre Beds (not Cattle Ranch x94, Polder x116); **UC Steam Shovel Crew** (x91-100) the same four
  + Cattle Ranch (not Polder). UB and UC therefore install and remove together with WN (as decision 19 says for UR UD UE).
- UB UC UE UR generators: the stale "(PROVISIONAL)" label on a dropped preferred technology now reads "(final plan: the
  technology was dropped (DECISIONS_R11 18) - fallback)" when `TECH_PLAN_R11.final` exists (no content change).

Proof - last line of `units_r11.py`:
`RESULT: 180 round-11 units, 233 edges (117 merge), 1 with a role lost, 0 with a target not later, 0 hidden-line faults
(EARLIER / NEVER TRAINABLE), 0 windows under 8 columns, 0 duplicate copies, 0 unknown edge ends, 0 WN build faults; 17
losses excused (inherited / sibling), 93 edges with target gates (listed)`. Shortest windows: 8 columns (ten units,
among them Condottieri and Eclipse Expedition). No live line is hidden earlier or made untrainable by any merge edge.
- The one "role lost" (RO Revenue Cutter -> Coast Guard Cutter: the Frigate clone's UnitAIs ASSAULT_SEA / SETTLER_SEA)
  is accepted, not changed: the source is a NEW unit, so nothing live stops being trainable; those roles stay with the
  live Frigate line (Frigate -> Iron Frigate), which the Revenue Cutter does not hide. Listed for the bench.
- Copies: Condottieri and UM's Knights Templar are both Knight copies at x55 with the attack AI, but the Templar is a
  world-unique formation (iMaxGlobalInstances 1, never upgrades - decision 7.3): not the same role (the scan treats
  world-unique units as their own role). 18 units carry no "clone of" comment (9 JC executives without a technology,
  UE drones, UM's Ten Thousand / The Thousand, Khabir Guides ...): compared by combat class instead - no copies.
- The four unit batches' own role scans after regeneration: UB 43 edges, UC 26, UE 31, UR 51 - each `0 with a role
  lost ... 0 windows under 8 columns`; verifiers UB / UC / UR 0 errors, UE 0 errors (1 warning as before).

## Item 4 - traditions (decision 19) - DONE

Through `staging\NA\_work\gen_na.py` (Types and picture ids unchanged):
- **PROMOTION_HZ_TRADITION_QUANTUM re-targeted**: was submarines + nuclear ships (+10 heal in neutral / enemy lands; the
  Quantum capstone at Field Theory x94 is inland and could never train them). Now **armour (tracked, wheeled, hi-tech,
  assault mechs, dreadnoughts) and aircraft** - the high-technology land and air units an inland city trains from the
  capstone's era on (the first: the Motor War Car and wheeled units at x94, tanks x99, aircraft x97); **+1 sight**
  (`iVisibilityChange`, an effect the AI values - the Screen's tradition uses it). New pedia on the Daventry
  experiment of 26 February 1935 (facts from Wikipedia "Chain Home", section "Daventry experiment", fetched 2026-11-28:
  Dowding asked for a demonstration, Wilkins proposed the BBC's Daventry shortwave transmitter, the van near Upper
  Stowe, a Heyford's four passes with a clear echo on three, 21 Chain Home stations at the outbreak of war). New art
  brief (radar mast and echo arcs): the picture `hz_promo_tradition_quantum` is ALREADY PAINTED to the old brief (atom
  orbits over a submarine sail) - **needs a repaint** (item 11).
- **PROMOTION_HZ_TRADITION_DOME fixed** (found by the check below): its capstone stands at x93 (Industrial) and the
  first aircraft come at x97 (Atomic) - no unit of the capstone's era could receive an aircraft-only tradition. Now
  aircraft (+1 air range, as before) AND explorers / recon units (+1 sight; among them the Dome's own Eclipse
  Expedition, x93). Pedia: one sentence added (explorers fixing their place by the stars), the ending names the new
  kinds. Picture brief unchanged (the painted picture stays valid).
- RN's and LB's capstones carry the coastal requirement (`bWater` 1, checked in the staged XML); so do RO's and LA's.
- `verify_na.py`: `30 traditions, 60 texts; 0 errors, 0 warnings` (the Quantum pedia shortened into its 300-650
  character window).

Check `content\r11\review\traditions_r11.py` -> `TRADITIONS_R11.txt` (unit set and hiding model of `units_r11.py`;
live units filtered by the planner's `generic()` - no heroes, no culture units; an inland capstone city trains no
DOMAIN_SEA unit). For every tradition: the capstone's technology column, coastal or inland, and the number of unit
kinds valid for the tradition that its city can train AT that column:

| tradition | capstone tech (column) | city | kinds at its column | examples |
|---|---|---|---|---|
| Sword | General Staff (91) | inland | 50 | Cavalry, Camel Gunner |
| Powder | War Rockets (76) | inland | 15 | Cannon, Bombard Elephant |
| Saddle | Veterinary Schools (76) | inland | 20 | Camel Cavalry |
| Crown | Court Society (75) | inland | 50 | Camel Cavalry, Bear Knight |
| Forum | Mass Petitions (75) | inland | 42 | City Guard, Cavalry |
| Trek | Guest Work (116) | inland | 1 | Immigrant |
| Guild | Scientific Management (95) | inland | 5 | Bulldozer, Steam Shovel Crew |
| Bazaar | Department Stores (93) | inland | 3 | Freight, Dragomans |
| Courier | Postal Reform (92) | inland | 3 | Freight, Dragomans |
| Jewel | Royal Manufactories (76) | inland | 51 | foot and mounted units |
| Kiln | Technical Ceramics (113) | inland | 22 | armoured units |
| Harbor | Enclosed Docks (75) | coastal | 13 | Frigate, Galleon |
| Cradle | Child Protection (95) | inland | 3 | Medic, Health Visitors |
| Alms | Welfare State (119) | inland | 65 | land military |
| Tomb | Garden Cemeteries (76) | inland | 51 | foot and mounted units |
| Feast | Carnival Season (57) | inland | 3 | Entertainer, Troubadours |
| Tongue | Decipherment (75) | inland | 6 | Adventurer, Epigraphic Expedition |
| Street | Garden Cities (91) | inland | 69 | land military |
| Net | Fish Hatcheries (93) | coastal | 16 | Hospital Ship, Bucket Dredger |
| Dome | Astrophotography (93) | inland | 5 (was 0) | Eclipse Expedition, Epigraphic Expedition |
| Helix | Mendelian Inheritance (95) | inland | 3 | Medic, Health Visitors |
| Gear | Feedback Control (92) | inland | 52 | gun, siege, wheeled units |
| Screen | Documentary Film (95) | inland | 1 | Blimp (aircraft from x97) |
| Quest | Polar Exploration (94) | inland | 6 | Eclipse Expedition, Market Hunters |
| Beacon | Arc Lighting (95) | coastal | 15 | Clipper, Commerce Raider |
| Frost | Gas Liquefaction (95) | inland | 53 | foot and recon units |
| Quantum | Field Theory (94) | inland | 8 (was 0) | Motor War Car, wheeled units |
| Ledger | National Accounts (116) | inland | 13 | aircraft (ships only if coastal) |
| Mirror | Physical Culture (91) | inland | 56 | foot and mounted units |
| Fathom | Submarine Cables (93) | coastal | 7 | Berdan's Sharpshooters, recon units |

`RESULT: 30 traditions, 0 without a valid unit kind the capstone city trains at its column`.
For the bench: Screen (1 kind at its column) and Trek (1 kind) are thin but valid.

## Item 5 - civics after the thread reviews (decision 22) - DONE

Re-run after the capstone and unit changes of items 2-4: `gen_ia.py gen_ib.py gen_ic.py gen_id.py gen_ie.py` (all exit
0; logs `_runs\<B>.gen5.log`) and their verifiers: IA / IB / IC `verify: OK`, ID `ERRORS: 0 WARNINGS: 0 NOTES: 48`, IE
`ERRORS: 0 WARNINGS: 2` (as before).
- `pairings_r11.py` (`_runs\pairings.txt`): 50 references, **`PAIRINGS: 0 errors`** - every thread building a civic
  names exists by exact Type in its staged thread batch; 2 are LATE (the civic's column before the building's: IA
  Filial Duty -> Birthing House x43 vs civic x41, Marriage by Consent -> Foundling Wheel x55 vs x48 - a line that acts
  once the building exists; known to the civics review). No thread building a civic names was dropped or moved.
- `ladder_r11.py` (`_runs\ladder.txt`, `LADDER_R11_tables.md` rewritten): the language ladder is **exactly decision
  22's**: Native 6/6, Trade 13/13, Interpreters 19/19, Sacred 22/23, Vernacular 25/26, Standard Tongue 28/29 (x69),
  Language Academies 31/32 (x70), **Codified 34/35** (x88), **Auxiliary Language 38/38** (x94), World Language 44/44,
  Multilingualism 47/47, Machine-Aided Translation 50/50, Plain Language 53/53, Universal Translator 61/61, Telepathic
  70/70 (x156), Habitat Creoles 76/80 (x170), Xenosemiotic 82/90 (x176); every rung WIN for the 16-city and the
  161-city empire. Its "SWAP (LOUD)" lines are the Codified / Auxiliary swap decision 22 rules on; its "AI stall"
  lines are the existing rungs' stalls the civics review left to the AI soak (LADDER_R11.md, "Language AI stalls that
  remain"), unchanged.

## Item 6 - RD without growth percent (decision 25)

Through `staging\RD\_work\gen_rd.py` (copy `gen_rd.py.pre_integration`): `SPACE_GROWTH = []` - the Spaceborn Creche
and the Habitat Gamete Bank (orbital, Spaceborn Childhood) lose their 3 percent growth. Health instead, under the
caps: the Gamete Bank health 2 -> 3 (Nanotech space cap 4 happiness + health); the Creche is at that cap already
(+2 happiness, +2 health) and gets nothing in place. Summaries and both Strategy texts no longer promise faster
growth. Proof: `verify_rd.py` 0 problems; **`validate_r11.py staging\RD`: `ERRORS: 0  WARNINGS: 0`** (was 2).

## Item 7 - stories and LG (decision 21) - DONE

- `staging\LG\Python\Contrib\HzGrandeur.py` (hand-written; copy `staging\LG\_work\HzGrandeur.py.pre_integration`): the
  constant was `ASK_SHARE = (2, 3)` (line 96) tested in `_canAsk` as `nMissing * 3 < len(lAll) * 2 -> no question`.
  Now `ASK_MIN_MISSING = 1` and `if not lAll or nMissing < ASK_MIN_MISSING: return False` - the surveyors' question
  comes while AT LEAST ONE of WM's 14 resources has no copy on the map. `canAsk`'s docstring and `notes_LG.md` (two
  places) say so. Round 7's / round 9's own two-thirds gates (`_othersFirst`) are theirs and unchanged.
- New test **R11** in `staging\LG\_work\review_tests_lg.py`: R11a six of the fake's seven map resources stand, one has
  no copy -> the human is asked; R11b all seven stand -> no question. The author's offline test Q13 encoded the old
  rule ("four of the six stand: no question") - rewritten to the new one (all seven of the set stand: no question).
- `gen_lg.py`: `stories: 3 of the three files present (EA EB EC), 60 stories in the table` / `prospect: 14 resources
  from prospect_WM.tsv` / `PROBLEMS: 0` - no refusal (the table was already current: "written: nothing").
- LG's five proofs, re-run (last lines):
  - a compile in python24.dll (`prepare_compile.py` + `compile_lg.py` via `run_py24.ps1`): `RESULT: 7 files compiled, 0 failed`
  - b bindings (`bindings_lg.py`): `RESULT: 89 method names, 3 enum values, 2 struct fields checked; 0 FAIL`
  - c offline test (`py_check\test_lg.py`) py24 / py3: `RESULT: 128 checks, 0 failed` / `RESULT: 128 checks, 0 failed`
  - c' generator test (`test_gen_lg.py`, scratch folder): `RESULT: 10 checks, 0 failed`
  - d patch apply / revert (`proof_patch_lg.py`, scratch copy): `RESULT: 23 checks, 0 failed`
  - e `validate_r11.py staging\LG` (`_work\validate_lg.txt`): `ERRORS: 0  WARNINGS: 0`
  - review tests py24 / py3: `RESULT: 22 checks, 0 failed` / `RESULT: 26 checks, 0 failed` (were 20 / 24: + R11a, R11b)
- `content\r11\review\stories_scan_r11.py`: `STORIES SCAN: 0 problems` (plan final; 0 stories on draft-only
  technologies; INFO: Interstellar Laser Links carries two stories, EA E10 and EC E10, as reviewed).

## Item 8 - re-homes on the final plan - DONE

`python tools\rehome_check_r11.py --all` (final plan, new-grid columns; table `content\r11\tools_wip\rehome_all_r11.tsv`). First run: 36 rows of 30 tables, all SAFE; the tool's acceptance refused two and one more broke decision 10's wonder limit. Withdrawn through their generators:
- RF `BUILDING_HZ_CITIZENS_ASSEMBLY` -> Citizens' Assemblies: d = -16, not a World Wonder (refused; the reviewer had measured -13). Stays on Cybersocial Integration.
- RB `BUILDING_MAIL_ORDER_CATALOGUE` -> Mail Order: d = +12, not a World Wonder (refused). Stays on Telegraph.
- RB `BUILDING_HZ_REPRAP_PROJECT` -> Personal Fabrication: a live World Wonder d = +20 (the tool accepts a wonder at d >= 10; decision 10 forbids more than 9 columns later). Stays on 3D Printing.
Second run: `33 rows from 30 tables ... verdicts: SAFE-EARLIER 14, SAFE-LATER 17, SAFE-SAME 2 / accepted: 33; refused: none / TOGETHER (the 33 rows at once): nothing waits a column or more longer than today; ... 14 things become usable earlier than today`. No row is FORBIDDEN (nothing whose technology is at column 24 or earlier or owned in the save), none of the withdrawn re-homes of decisions 24-26 is among them, no live wonder moves more than 9 columns later (largest: Sun Tzu +8, Hero's Automaton Theatre +8).

**The final re-home list** (what changes for content the player may already know; d = columns on the new grid):

| batch | Type | from | to | verdict | d | wonder |
|---|---|---|---|---|---|---|
| RW | BUILDING_SUN_TZUS_ART_OF_WAR | MILITARY_TRAINING | HZ_MILITARY_TREATISES | SAFE-LATER | 8 | yes |
| RP | BUILDING_FIREWORKS_SHOP | GUNPOWDER | HZ_FIRE_LANCES | SAFE-EARLIER | -11 | no |
| RF | BUILDING_HZ_ALTHING | PARLIAMENTS | HZ_THING_ASSEMBLIES | SAFE-EARLIER | -7 | yes |
| RG | BUILDING_VENETIAN_ARSENAL | GUNPOWDER | HZ_ARSENAL_PRODUCTION | SAFE-EARLIER | -5 | yes |
| RG | BUILDING_COTTAGE_INDUSTRY | REPLACEABLE_PARTS | HZ_PUTTING_OUT_SYSTEM | SAFE-EARLIER | -12 | no |
| RB | BUILDING_TROYES_TRADE_FAIR | CHARTERS | HZ_TRADE_FAIRS | SAFE-LATER | 5 | yes |
| RB | BUILDING_SCARBOROUGH_FAIR | CHARTERS | HZ_TRADE_FAIRS | SAFE-LATER | 5 | yes |
| RB | BUILDING_DEPARTMENT_STORE | CONSUMERISM | HZ_DEPARTMENT_STORES | SAFE-EARLIER | -6 | no |
| RJ | BUILDING_HZ_MALACHITE_LAPIDARY_WORKS | ROMANTICISM | HZ_ROYAL_MANUFACTORIES | SAFE-EARLIER | -3 | no |
| RO | BUILDING_HZ_DELTA_WORKS | HZ_CIVIL_DEFENSE | HZ_COASTAL_ENGINEERING | SAFE-LATER | 5 | yes |
| RD | BUILDING_ORPHANAGE | CIVIL_SERVICE | HZ_FOUNDLING_HOSPITALS | SAFE-LATER | 7 | no |
| RA | BUILDING_ALMSHOUSE | CIVIL_SERVICE | HZ_ALMSGIVING | SAFE-EARLIER | -2 | no |
| RA | BUILDING_FOUNDATION | USURY | HZ_PIOUS_ENDOWMENTS | SAFE-LATER | 6 | no |
| RA | BUILDING_WORKHOUSE | SOCIAL_CONTRACT | HZ_POOR_RELIEF | SAFE-LATER | 8 | no |
| RT | BUILDING_MAUSOLEUM_OF_MAUSSOLLOS | CALENDAR | HZ_MAUSOLEA | SAFE-LATER | 6 | yes |
| RT | BUILDING_ROYAL_TOMB | CALENDAR | HZ_MAUSOLEA | SAFE-LATER | 6 | no |
| RT | BUILDING_PERE_LACHAISE_CEMETERY | MEDICINE | HZ_GARDEN_CEMETERIES | SAFE-EARLIER | -8 | yes |
| RT | BUILDING_GENEALOGY_CENTER | ARCHEOLOGY | HZ_PARISH_REGISTERS | SAFE-EARLIER | -6 | no |
| RE | BUILDING_THEATRE_OF_DIONYSUS | DRAMA | HZ_CIVIC_FESTIVALS | SAFE-LATER | 1 | yes |
| RE | BUILDING_FESTIVAL | DEMOCRACY | HZ_CIVIC_FESTIVALS | SAFE-LATER | 6 | no |
| RE | BUILDING_CRYSTAL_PALACE | IMPERIALISM | HZ_WORLD_EXHIBITIONS | SAFE-LATER | 2 | yes |
| RE | BUILDING_HZ_WORLDS_COLUMBIAN_EXPOSITION | HZ_PACKAGE_TOURS | HZ_WORLD_EXHIBITIONS | SAFE-EARLIER | -2 | yes |
| RL | BUILDING_HZ_SCHOOL_FOR_THE_DEAF | HZ_PSYCHIATRY | HZ_SIGN_LANGUAGES | SAFE-SAME | 1 | no |
| RL | BUILDING_HZ_JEUNES_SOURDS | HZ_PSYCHIATRY | HZ_SIGN_LANGUAGES | SAFE-SAME | 1 | yes |
| RL | BUILDING_ROSETTA_STONE | ARCHEOLOGY | HZ_DECIPHERMENT | SAFE-LATER | 4 | yes |
| RN | UNIT_HZ_HERRING_BUSS | MERCANTILISM | HZ_HERRING_FISHERY | SAFE-EARLIER | -8 | no |
| RZ | BUILDING_HZ_URANIBORG | ASTRONOMY | HZ_NAKED_EYE_OBSERVATORIES | SAFE-EARLIER | -6 | yes |
| RZ | BUILDING_JAMES_WEBB_SPACE_TELESCOPE | EXOPLANET_DISCOVERY | HZ_SPACE_TELESCOPES | SAFE-EARLIER | -8 | yes |
| RZ | BUILDING_NEUTRINO_OBSERVATORY | IMAGINARY_PHYSICS | HZ_MULTI_MESSENGER_ASTRONOMY | SAFE-LATER | 5 | no |
| RZ | BUILDING_HZ_HYPERTELESCOPE | PLANET_SCOUTING | HZ_HYPERTELESCOPES | SAFE-LATER | 1 | yes |
| RR | BUILDING_HZ_HEROS_AUTOMATON_THEATRE | ANCIENT_MACHINERY | HZ_AUTOMATA | SAFE-LATER | 8 | yes |
| LB | BUILDING_MARTIAN_ORBITAL_MIRROR_ARRAY | PHOTONIC_SATELLITES | HZ_ORBITAL_REFLECTORS | SAFE-LATER | 4 | no |
| LM | UNIT_HZ_BARBER_SURGEON | BATTLEFIELD_MEDICINE | HZ_BARBERING | SAFE-EARLIER | -5 | no |

## Item 9 - the language-ladder tool (decisions 6.4 / 22) - DONE, nothing applied

- `tools\language_ladder.py` (copy `tools\language_ladder.py.bak_r11b`): the prepared v2 value of `CIVIC_CODIFIED`
  38/38 -> **34/35** (decision 22; Auxiliary Language takes 6.4's 38/38 position), docstring says so. The other seven
  v2 values already were decision 22's (Native 6/6, Trade 13/13, Interpreters 19/19, World Language 44/44, Universal
  Translator 61/61, Telepathic 70/70, Xenosemiotic 82/90).
- `tools\language_ladder_v2_pack.py` checked against decision 22 for the pack rungs: Vernacular 25/26, Multilingualism
  47/47 (staging TI), Language Academies 31/32, Plain Language 53/53 (staging VB), Sacred Language keeps 22/23 -
  **all exactly decision 22**; no change. `check` on the real staging: `state: v1 (decision 1)` (nothing applied).
- Proof `content\r11\review\ladder_tool_proof_r11.py <scratch>` (log `_runs\ladder_tool_proof.txt`) on a COPY of the
  installed `Assets\XML\Civilizations\CIV4CivicInfos.xml` and its `.pre-language-ladder.bak` (the game's file only
  read): the copy is v1; `--v2` = decision 22 for all eight core rungs (10 numbers changed) and nothing outside those
  numbers; `--undo` = the backup byte for byte; v1 again = the installed bytes; `--v2` then `--undo` = the backup;
  installed file untouched. **`RESULT: 7 checks, 0 failed`**. The real file: `--check` "v1 applied already".

## Item 10 - the weave and the guide - DONE

- `content\r11\weave`: `techweave.py emit` (profile r11; log `review\_runs\weave_emit.txt`) - **0 author-row
  rejections** (the architect's 08:07 emit had 13: the eleven dropped technologies' rows and two malformed LA lines; the
  thread reviews removed them; the Trek's TECH_HZ_GUEST_WORK has its row in `techs_RM.tsv`). `every tech has author
  data`; placeholder texts: 0 keys (2,078 keys of new technologies defined by staged batches); exit 0. Its four
  "1 flavours (the guide asks for two to four)" warnings fixed through the generators: `gen_lq.py` Statistical Mechanics
  (+ PRODUCTION 2), Particle Physics (+ PRODUCTION 2), Dark Matter Searches (+ CULTURE 2); `gen_lf.py` Laser Cooling
  (+ PRODUCTION 2); verify_lq / verify_lf clean. Left as they are: 13 "FLAVOR_MILITARY above 3" warnings, all on the
  military threads RW and RP (the guide allows it for military technologies).
- `techweave.py verify` (log `review\_runs\weave_verify.txt`): **`verify: 55 checks, 0 FAILED - the emitted files
  encode the plan, and revert gives back the original bytes`**. Its informational line about the LIVE core file
  ("patched but stale ... 202 of the technologies the patched core file requires are defined by NO module tech file")
  stood in the architect's 08:07 log too: it describes the round-11 patch against round 8's installed module, not the
  game as it is (the installed `CIV4TechInfos.xml` names none of the 202 - checked); the install applies module + patch
  together.
- `python tools\gen_kz.py` (log `review\_runs\gen_kz.txt`): 10 pages, 63 hints, 57 staged batches read, plan final;
  `validate_r11.py staging\KZ`: `ERRORS: 0  WARNINGS: 0`. New check `content\r11\review\kz_names_r11.py`: every
  `[LINK=Type]label[\LINK]` of KZ against the Type's CURRENT display name (staged Description text, else the plan,
  else the installed game) + no dropped technology + none of the old forms (Grand Boulevards / Habitat Clusters as
  civic labels, Pony Express, Interspecies Accord, Geodesic Mission, Mechanized Corps, Line Infantry): **`KZ NAMES: 481
  links checked, 0 problems`**. The guide uses the current names the brief lists - "Great Renovation" and "Orbital
  Megalopolis" (Urbanism), "New English Dictionary" (the Tongue's capstone), "Russell, Majors and Waddell" (JC),
  "Winchester Diving Works", "Great Law of Peace", "Gross National Happiness" - all equal to their batches' current
  display names (they are the names decisions 17-26 gave; none of the old forms appears).
- **KZ's ladder warning - explained, not a fault:** `the language ladder does not rise at every rung: Standard Tongue
  28/29 -> Language Academies 26/28; World Language 44/44 -> Multilingualism 41/41; Machine-Aided Translation 50/50 ->
  Plain Language 45/45`. KZ reads the core rungs from `language_ladder.py`'s v2 column (now decision 22's) but the
  three PACK rungs from the staged TI / VB files, which keep decision 1's values until install step L2
  (`language_ladder_v2_pack.py apply` + `gen_ti.py` / `gen_vb.py`, `tools\INSTALL_PLAN_R11.md`). L2 runs BEFORE the
  assembly (A1), and assemble re-runs gen_kz, so the installed guide shows the rising ladder. The bench should look at
  that page once.

## Item 11 - pictures (re-run in item 12)

Script `content\r11\review\art_ids_r11.py` -> **`content\r11\review\ART_IDS_R11.tsv`** (`id kind batch status module`).
Requested = every row of the 58 batches' `art_<B>.tsv` + WM's `glyphs_WM.tsv`; painted = the ids of every
`art\icons_r11_*.py` (their `ICONS` registry, imported read-only as `build_art.scene_registry()` does - one scene paints
an id's icon and its splash / event) and `art\glyphs_r11_*.py` (`CELLS`); every module imported cleanly (none parsed).
First run: **1,534 requested (id, kind) rows: 1,519 painted, 15 MISSING, 2 painted-but-unrequested, 0 in work**
(the thread and technology painters had already delivered every id of their batches).
- MISSING: WM's 14 resource glyphs `hz_glyph_<name>` (kind glyph; no `art\glyphs_r11_wm.py` exists - the font cells
  are -68 ... -55, decision 20) and LG's event picture `hz_lg_surveyors` (the surveyors' question).
- painted-but-unrequested: `hz_mechanized_corps` (icons_r11_rw; the unit stays dropped, item 3) and
  `hz_civic_interspecies_accord` (icons_r11_ie; the civic was dropped with its technology, decision 22) - unused, they
  cost nothing in the game unless packed (build_art packs requested ids only).
- Changes this pass made to requests: `hz_condottieri` (icon) is requested again (RW) - already painted; `hz_geodesic_mission`
  is no longer requested (RZ) - it had not been painted. **`hz_promo_tradition_quantum` must be REPAINTED**: its brief
  changed (radar mast and echo arcs, item 4) but the painted scene follows the old one (atom orbits over a submarine
  sail). Briefs changed for no other id (the Dome's tradition brief is unchanged).

## Item 12 - final state (run 20261128-162955) - DONE

`run_all_r11.py --start` again over all 58 batches after items 2-11 (rows in `INTEGRATION_STATE_R11.tsv`, copy
`_runs\INTEGRATION_STATE_R11.final.tsv`, logs `_runs\<B>.<step>.log`):
- generators: 58 of 58 exit 0;
- `validate_r11.py`: **ERRORS 0 in all 58** (warnings 147 in all; per batch as before: NA 30, UE 18, IE 14, IA 11 ...);
- `names_r11.py --batch`: 0 clashes in 57; LG 13 (text fragments, see the summary);
- verifiers: 0 errors everywhere (LG: review tests `RESULT: 26 checks, 0 failed`, generator test `RESULT: 10 checks, 0
  failed`); role scans UB UC UD UE UR: 0 roles lost, 0 targets not later, 0 hidden-line faults, 0 windows under 8;
- marks: no PROVISIONAL line; FALLBACK lines only in IB IC IE WN (their generators' final fallbacks, unchanged).
Re-run after the final run: `capstones_r11.py --tsv` - all thirty 0.97-1.04, no proposal; `art_ids_r11.py` - 1,534
requested rows, 1,519 painted, 15 MISSING (WM 14 glyphs, LG 1), 2 painted-but-unrequested, nothing "in work" any more.
Scripts of this pass (all in `content\r11\review`): `run_all_r11.py`, `snap_r11.py`, `capstones_r11.py`,
`caprule_r11.py`, `units_r11.py`, `traditions_r11.py`, `ladder_tool_proof_r11.py`, `kz_names_r11.py`, `art_ids_r11.py`,
`counts_r11.py`; tables `INTEGRATION_STATE_R11.tsv`, `CAPSTONES_R11.tsv`, `UNITS_R11.txt`, `TRADITIONS_R11.txt`,
`ART_IDS_R11.tsv`.
