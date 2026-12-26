ACCEPTED (after fixes, 2026-11-15 01:00) - findings 6-8 applied: the merge file now holds 21 edges, without Sentinel,
Shockwave APC, EMP SAM Infantry, Tesla Infantry -> Planetary Guard, Fusion Destroyer / Fusion Cruiser -> Arsenal Ship,
Medevac Dropship -> Suspended Animation Team, 007 -> Cyber Operative, Street Gang -> Darknet Syndicate; the War Robot
took over the Assault Mech's interception 20 and bombard 20. Role scan of the remaining edges: only ACV, Droid Tank and
Super Soldier lose AI roles that stay in the game through other live units. hz_validate 0 / 0, validate_r8 0 / 0,
verify_md 0 / 0 (with its new section 3b, the same role rule).

## Findings added 2026-11-15 (role scan of every upgrade edge)

A city cannot train a unit while all its upgrade targets are available to it (`CvCity::canTrain`, `CvCity.cpp` 2301;
`allUpgradesAvailable` 2026-2130 also follows the target's own upgrades). So a merge edge from a live unit that had
no upgrade into a new unit hides that live unit - and every unit whose chain leads into it - in every city that can
train the new unit. The Planetary Guard and the Arsenal Ship have no building gate, so that is every Earth city / every
coastal city from x138 / x141 on. Scan: `content\r8\review\_work\r8-rev-units\role_scan.py` (153 edges; what the
source has that the target lacks).

6. **BLOCKER - Sentinel -> Planetary Guard removes the whole Earth police line.** `zDepend_Horizons_MD_...`
   `UNIT_SENTINEL` (LAW_ENFORCEMENT, PROPERTY_CONTROL, crime PropertyManipulators, investigation 200, no live upgrade)
   gets the Planetary Guard (HITECH, CITY_DEFENSE, no crime effect, no investigation) as its only target. From Atomic
   Scale Engineering on, the Sentinel is hidden; through the recursion so are MD's Drone Patrol (-> Sentinel), the
   Police Mech (-> Drone Patrol), SWAT Team and Public Forces (-> Police Mech): no unit can be trained against crime in
   any Earth city for the rest of the game - in the player's 161-city empire, and for the AI, whose crime answer is
   PROPERTY_CONTROL units. **Do:** drop the Sentinel -> Planetary Guard edge (the Sentinel stays the end of the police
   line). The edge was the coordinator's call; the coordinator is asked to confirm the drop.
7. **FIX - EMP SAM Infantry -> Planetary Guard removes the anti-air infantry.** The SAM line (Mobile SAM -> ACV SAM ->
   EMP SAM Infantry, interception 70) disappears at x138 for a unit with interception 30. **Do:** drop the edge.
   (Shockwave APC -> Planetary Guard, also the coordinator's, takes away the last APC's cargo 5 the same way - the
   coordinator may want to drop it too; Tesla Infantry and Super Soldier -> Planetary Guard are fine.)
8. **FIX - Fusion Destroyer and Fusion Cruiser -> Arsenal Ship remove the fleet's anti-air and missile cruisers.** Both
   live units end their lines (interception 20; the cruiser carries 6 missiles); with the Arsenal Ship (no
   interception, no cargo) as their only target they vanish from every coastal city at x141. **Do:** keep only Fusion
   Battleship -> Arsenal Ship (the battle line it really continues).

Accepted side effects (notes): Medevac Dropship -> Suspended Animation Team loses the dropship's cargo 2 after x125 (the
healing role stays); Assault Mech -> War Robot loses interception 20 and bombard 20 (Diamondoid Tank bombards 45);
Droid Tank -> Diamondoid Tank loses COUNTER, Super Soldier -> Planetary Guard ATTACK_CITY, Tesla Infantry -> Planetary
Guard its collateral 110, ACV -> Quadruped Scout its combat roles - each role stays in the game through live units no
round-8 edge touches (Planetary Guard COUNTER, War Robot ATTACK_CITY, Walker Artillery collateral 200 and Levitation
Artillery 100).

Status 2026-11-15: findings 7 and 8 fixed by r8-md (SAM, Fusion Destroyer, Fusion Cruiser edges dropped; Fusion
Battleship -> Arsenal kept). The coordinator confirmed dropping finding 6 (Sentinel -> Planetary Guard) and also
Shockwave APC -> Planetary Guard; waiting for r8-md's regeneration.

---- original review (2026-11-15) ----
ACCEPTED (r8-rev-units, 2026-11-15) - no BLOCKER, no FIX; notes only

# Review of batch MD (sixteen Earth units, Information to Stellar, incl. the home guard)

Reviewer: r8-rev-units. Read: `notes_MD.md`, `_work\gen_md.py` (table), `_work\diff_out.txt` (spot), staged XML, every
pedia text. Checker: `content\r8\review\_work\r8-rev-units\units_check.py` (output `out_MD.txt`; `--live` for the
live neighbours' upkeep, bombard, air and interception values).

Runs: `hz_validate` 0 / 0; `validate_r8` 0 / 0; `verify_md` 0 / 0; `names_r8 --batch MD` 0 clashes; my checker: only
"SPY-only UnitAIs" on Cyber Operative and Deep-Cover Officer - every live spy is the same (human-only by nature).

## Findings

1. **NOTE - the points the coordinator asked about.**
   * **Nanoids as a free promotion** on the Self-Repairing War Robot: right choice. `PROMOTION_NANOIDS` is live
     (`iSelfHealModifier` 10, qualifies on ROBOT / HITECH / CLONES / DREADNOUGHT / ASSAULT_MECH), live units already
     carry it free, and a unit's own `FreePromotions` bypass its Combat IV prerequisite and Nanorobotics tech
     (facts 5.2). Better than inventing a self-heal value on the unit.
   * **Interception 25 on the Active Protection Tank**: in line - Thermobaric Tank 10, Police Mech 10, Sentinel 20,
     Assault Mech 20, EMP SAM Infantry 70. A tank with a quarter chance is not an air-defence unit.
   * **Spy upkeep** 3,000 (x98) and 6,000 (x112) interpolates the live 007 1,500 (x81) and Nanite Spy 10,000 (x125);
     the live spy line uses these large numbers itself (Spy 10, Agent 100, Special Agent 1,000).
   * **Three units on x138** (Planetary Guard and Diamondoid Tank on Atomic Scale Engineering, Directed-Energy
     Interceptor on Fusion Spacecraft): the Stellar home guard has few live technologies to stand on; acceptable.
2. **NOTE - play.** Every unit sits on its line's curve: Active Protection Tank 130 / 2,300 between Thermobaric 120 and
   Stealth Armor 140; Planetary Guard 280 / 8,800 (Sentinel 220 / 7,000); Diamondoid Tank 290 / 9,100 with the
   Dreadnought Armor's upkeep 151 and bombard 40 -> 45; War Robot 340 / 9,800 (Hi-Tech Robot 290 / 8,300); Swarm
   Command Fighter 215 and Directed-Energy Interceptor 260 air combat after the Orbital Fighter's 180; Arsenal Ship
   185 / 10,500, bombard 45 (Fusion Battleship 150 / 7,700, 35). All Earth units carry `MAPCATEGORY_EARTH` only; the
   home guard does not leak into space.
3. **NOTE - engine.** Own group-0 art defines, live technologies, consistent UnitAIs; 30 merge entries hold `Type` +
   `UnitUpgrades` + `FormationType` DEFAULT, no lost tag on any live definition. The guide's required edge Spy ->
   Intelligencer is there, and the two coordinator-ordered edges Shockwave APC / Sentinel -> Planetary Guard.
4. **NOTE - facts (no quotation; every named person dead).** Checked against sources: Drozd first operational APS,
   about 250 T-55s of the Soviet Naval Infantry 1981-82 (en.wikipedia.org "Drozd"); Hardiman 1965-1971, designed load
   340 kg, never switched on with a person inside (en.wikipedia.org "Hardiman"). Also right: Trophy's first combat
   intercept 1 March 2011; Stuxnet reported 17 June 2010; Abel 1957 / Glienicke 1962; the ten illegals 27 June and
   Vienna 9 July 2010; Tor 2002, Silk Road 2011-2013, WannaCry May 2017; V-22 first flight 19 March 1989; BigDog 2005,
   LS3 at RIMPAC 2014; Perdix 103 drones October 2016; Saenger-Bredt 1944, X-20 1957-1963; GE diamond December 1954,
   Feynman 29 December 1959; the Illinois self-healing polymer 2001; Airborne Laser 11 February 2010, cancelled
   December 2011; Metcalf's arsenal ship and the 1996-1998 programme. Texts on weapons and crime read as museum
   labels. ASCII only.
5. **NOTE - cross-batch chains** close well with MC: MC Long-Range Patrol -> live Unmanned Trike -> MD Quadruped Scout;
   MC Detective Squad -> live SWAT -> Police Mech -> MD Drone Patrol. No new edge needed for MD.
