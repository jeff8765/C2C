ACCEPTED (after fixes, 2026-11-15 00:27) - both FIX applied and re-checked; the rest are notes

# Review of batch NS (space promotions)

Reviewer: r8-rev-units. Read: `staging\NS\notes_NS.md`, `_work\gen_ns.py` (the whole generator), `_work\verify_ns.py`
(its rules), all five staged XML files, `subcombats_NS.tsv`, `art_NS.tsv`; engine source as cited. Scratch scripts:
`content\r8\review\_work\r8-rev-units\` (`schema_order.py`, `ns_coverage.py`, `ns_live.py`).

Runs (2026-11-14, about 23:40):
* `python staging\NS\_work\verify_ns.py` -> `verify_ns: 0 errors, 1 warnings` (no live unit carries SPACE_CARRIER - right,
  only MS's carrier and tenders will).
* `python tools\hz_validate.py staging\NS` -> `ERRORS: 199 WARNINGS: 14`. Every error is one of two kinds the tool cannot
  know yet: (a) 196 "unknown identifier" for `UNITCOMBAT_HZ_SPACE_*` / `PROMOTIONLINE_HZ_SPACE_*` and 12 "text key not
  referenced" + 2 "file name does not match any known kind" warnings, because hz_validate has no UnitCombatInfo /
  PromotionLineInfo kind (facts 3.1); (b) 3 "unknown tech" for the draft technologies `TECH_HZ_DIRECTED_ENERGY_DEFLECTION`,
  `TECH_HZ_CYCLER_ORBITS`, `TECH_HZ_IN_SPACE_ASSEMBLY` (all three are rows of `TECH_DRAFT_R8.tsv`: CR / CV / CV). No other
  error.
* `python content\r8\tools_wip\validate_r8.py staging\NS` -> `ERRORS: 0 WARNINGS: 2` - both are false positives of rule
  R8-N6 (finding 3).
* `python content\r8\research\coordinator\names_r8.py --batch NS` -> `0 clash(es)` (exit 0).

## Findings

1. **FIX - Boarding II, IV, V: `iCaptureProbabilityModifierChange` puts Earth-only captives into space.**
   File `Modules\Horizons\Horizons_NS_CIV4PromotionInfos.xml`, `PROMOTION_HZ_SPACE_BOARDING2`, `_BOARDING4`,
   `_BOARDING5` (`gen_ns.py` LINES, key SPACE_BOARDING). The only thing in the game that reads a unit's capture
   probability is the Python mod `Assets\Python\DancingHoskuld\CaptureSlaves.py` `onCombatResult` (registered in
   `Assets\Config\init.xml` line 103; the DLL only shows it in the help, `CvGameTextMgr.cpp` 2556): when a LAND-domain
   attacker beats a LAND-domain unit that has no capture type, it rolls `captureProbabilityTotal()` and creates a
   `UNIT_CAPTIVE_MILITARY` on the WINNER's plot. Space hulls are `DOMAIN_LAND`, so a boarding ship that wins in space
   makes a "Captive - Military" in open space; that unit has `MAPCATEGORY_EARTH` only and `CvUnit::canEnterPlot`
   (`CvUnit.cpp` 5755) refuses every plot outside its categories - it is stranded for good (facts 3.2 trap 6: "Earth-only
   captives stranded in space = avoid"). The text "seize a hull intact" also promises something the mechanic does not do.
   **Do:** remove `iCaptureProbabilityModifierChange` from the three ranks and put `iCaptureResistanceModifierChange` 10
   in its place (same ranks; the AI scores it, `CvPlayerAI.cpp` 30674; it lowers the chance that the enemy makes a
   captive out of the unit, and matches "hold their own corridors against boarders"). Rewrite rank II's sentence so it
   no longer says the team seizes hulls (e.g. "Boarding teams learn to fight through a hull deck by deck and to hold
   their own corridors against boarders."). Re-run verify / validators.

2. **FIX - Point Defense: collateral protection 85 is above every live line.** `PROMOTION_HZ_SPACE_POINT_DEFENSE1..5`
   give `iCollateralDamageProtection` 15+15+15+15+25 = 85. Live lines top out at Trench 60, Drill 55, Electromagnetic
   Armor 30, Shielding 30 (`XML\Units\CIV4PromotionInfos.xml`, summed per line). With MS writing a monitor whose job is
   bombardment (collateral), an 85 percent line on every enemy hull makes that role nearly useless. The defense part
   (10/10/10/10/15 = 55) is in range (live Armed Guard 50). **Do:** use the same steps for collateral protection as for
   defense: 10 / 10 / 10 / 10 / 15 (total 55, like Drill).

3. **NOTE - validate_r8 R8-N6 warnings on Boarding I and III are false positives.** The rule says `iCityAttack` /
   `iCityDefense` are not read by `AI_promotionValue`; they are: `kPromotion.getCityDefensePercent()` at
   `CvPlayerAI.cpp` 29206 (CITY_DEFENSE units x / 30) and `getCityAttackPercent()` at 30591 (ATTACK / ATTACK_CITY).
   Nothing for NS to do; reported to the coordinator for the tool's owner.

4. **NOTE - the first zDepend merge onto pack units is sound by the source.** `CvUnitInfo::copyNonDefaults`
   (`CvUnitInfo.cpp` 4995-5874) keeps everything the 55 live entries carry that the sparse entry leaves empty: the
   outcome missions / Actions of the worldships, seed ships, liners and the Zero-G Acrobats (5800-5808: taken over when
   the new list is empty), `KillOutcomes` (5798), `PropertyManipulators` (5431), `TrainCondition` (5433), mesh groups and
   the button (5812-5852, 5870), `iMaxGlobalInstances` (5007), `iAdvancedStartCost` (5346); `SubCombatTypes` are united
   (5539). The four other merge losses (facts 3.2 trap 1) do not occur on these units (generator scans them; I re-checked
   the defining files: Pepper2000, Horizons UN / OU / AX / QP, the OT and TX zDepend entries; the disabled
   `P2K_Multimaps_Test` copies are not loaded, MLF `bLoad 0`). `zDepend_Horizons_NS_...` sorts after every
   `Horizons_*` file of the folder, and the union does not depend on order anyway. Stays on the game-test list
   (notes "Game tests"): one pack unit's pedia after install (Patrol Corvette strength, a worldship's Depart action).

5. **NOTE - schema order.** The promotion entries put `UnitCombats` / `NotOnUnitCombatTypes` right after
   `iLinePriority`, while `C2C_CIV4UnitSchema.xml` lists `UnitCombats` near the end; my order checker flags 69 such
   places - and 1,114 in the live core `CIV4PromotionInfos.xml`, which loads. The loader reads promotion children by
   name; no action. Every tag NS uses is declared for its element (0 undeclared tags in all four module files).

6. **NOTE - civilian hulls and promotion readiness.** Long Patrol and Damage Control qualify on `SPACE_HULL`, so civil
   craft (settler ships, freighters, worldships, the 21 P2K space workers, Zero-G Acrobats) can take them. These units
   already qualify for 15-54 promotions today (`research\r8-res-units\promo_reach.py`: Nanoworker 15, Bulk Freighter 35,
   Planetary Settler 29, Zero-G Acrobats 54), so they already receive production experience and can be "ready"; a unit
   that turns ready while automated is woken and its automation cancelled (`CvUnit::setPromotionReady`, `CvUnit.cpp`
   18372-18398; tested every turn from `CvUnit::doTurn` 1791). Civilians gain XP only at creation, and the live flat
   sources are small (civics / traits `iFreeExperience` -3..+5; no building has the tag), so a later rank's technology
   can rarely wake an automated craft. No action; worth one glance in the game test (an automated space worker when
   Cycler Orbits or In-Space Assembly arrives).

7. **NOTE - coverage.** Every live space unit of the mod and the pack is merged or listed as skipped, except
   `UNIT_ENERGY_ENTITY` (Energy Swarm, P2K, x149, `SPACE_WORKER`, no map category): not a craft, harmless to leave out;
   add it to `SKIPPED` with a reason if you touch the generator anyway. The three GALACTIC-only units are merged
   harmlessly; the dead FTL units are not merged (right).

8. **NOTE - technologies.** Live fallbacks are all enabled and rise with the rank (`tech_tree_r8.tsv`): Gunnery x133 /
   x138 / x145, Evasion x128 / x130 / x143, Point Defense (r8 CR) / x131 / x144, Boarding x116 / x129 / x146, Long Patrol
   (r8 CV) / x134 / x144, Damage Control (r8 CV, Nanotech) / x133 / x141. The three draft technologies sit before the next
   rank's (Directed-Energy Deflection leads to Planetary Defenses in the draft). `TECH_PLAN_R8.tsv` has no round-8 rows
   yet: re-check the three names when the architect delivers (the generator's switch makes that a one-line change).

9. **NOTE - balance otherwise in range.** Per line, against live lines: Gunnery attack 55 (Feral / Savage Beast 75,
   Berzerker 70), Evasion withdrawal 55 (Escape 80, Back Down 75, Tactics 70), Boarding city attack 55 (City Raider 100,
   Urban Tactics 75), upkeep -20 (live -75 single), self-heal +5 in one rank (live lines 7 over five ranks). The hulls go
   from one qualifying promotion to six lines; the generic Combat lines stay closed to them (no COMBATANT added) - a good
   choice. Every rank has an effect the AI scores (`AI_promotionValue`).

10. **NOTE - facts and texts (all six rank-I histories checked).** Rangekeeper on USS Texas 1916 (en.wikipedia.org
    "Rangekeeper": "The US Navy's first deployment of a rangekeeper was on the USS Texas (BB-35) in 1916."); 32 ISS
    debris avoidance manoeuvres since 1999 per NASA's December 2022 analysis (space.com reports of it; later counts 39
    by November 2024 - the text's "between 1999 and the end of 2022" is fair); Phalanx by General Dynamics Pomona,
    prototype on the destroyer leader USS King 1973, first full fit USS Coral Sea 1980 (en.wikipedia.org "Phalanx CIWS",
    verbatim); corvus at Mylae 260 BC after Polybius; Polyakov 437 days on Mir, January 1994 - March 1995, died
    7 September 2022; Skylab launch damage 14 May 1973, parasol through the scientific airlock, solar wing freed on the
    EVA of 7 June 1973. No quotation, no living person. ASCII only, no forbidden characters, no long dashes.

## Re-check after the author's fixes (2026-11-15 00:27)

* Finding 1: no `iCaptureProbabilityModifierChange` left in the promotion file; `iCaptureResistanceModifierChange` 10
  on Boarding II, IV, V; rank II now reads "Boarding teams learn to fight through a hull deck by deck and to hold their
  own corridors against boarders."
* Finding 2: Point Defense collateral protection 10 / 10 / 10 / 10 / 15 (total 55).
* Note 7: `UNIT_ENERGY_ENTITY` listed as skipped in `subcombats_NS.tsv` with its reason.
* Note 8: the three round-8 technologies are now rows of `TECH_PLAN_R8.tsv` under the same Types (In-Space Assembly
  Nanotech, Cycler Orbits and Directed-Energy Deflection Transhuman; costs 53,253 / 65,511 / 80,635 - each below its
  line's next rank: Self-Replicating Machines 90,183, Nuclear Pulse Propulsion 93,709, Planetary Defenses 83,654).
* Runs: `verify_ns` 0 errors / 1 warning (CARRIER - MS); `hz_validate` 199 / 14, the same tool-limit kinds as before;
  `validate_r8` 0 errors / 0 warnings (the R8-N6 false positive is gone).
