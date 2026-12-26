ACCEPTED (r8-rev-units, 2026-11-15) - no BLOCKER, no FIX; notes only

# Review of batch NV (nine role lines of four ranks, 36 promotions)

Reviewer: r8-rev-units. Read: `notes_NV.md`, `promos_NV.tsv`, `_work\gen_nv.py` (table), both module files, all 36
texts. Engine read for this review: `CvUnitInfo::canAcquireExperience` (`CvUnitInfo.cpp` 1142-1156) and its callers,
`CvCity::getProductionExperience` / `addProductionExperience` (`CvCity.cpp` 3211-3294), `CvPlayerAI::AI_promotionValue`
at 27783 ff. and 31711-31713, `CvCity::getCelebrityHappiness` (5686-5693, 5814). Scratch: `promo_reach_full.py` in
`content\r8\review\_work\r8-rev-units\` (every promotion a unit qualifies for, live data).

Runs: `verify_nv` 0 errors / 8 accepted warnings; `hz_validate` 36 errors / 10 warnings - all "unknown
PROMOTIONLINE_HZ_*" and the line-file kind / line-name texts the tool cannot read yet; `validate_r8` 0 / 0;
`names_r8 --batch NV` 0 clashes (the workers' line is now Groundwork, no clash with MB's Navvies).

## Findings

1. **NOTE - the coordinator's question: what follows from rank I's own UnitCombats.** `canAcquireExperience` is true
   when some promotion lists the unit's MAIN combat in its own `UnitCombats`; it has exactly two callers - the
   production-experience bonus at creation (`CvCity.cpp` 3227: specialist, unit-combat and domain free XP) and two help
   texts (`CvGameTextMgr.cpp` 19521, 19985). So missionaries, work boats, entertainers and the pack's troupes now arrive
   with the city's domain / unit-combat experience. What they can spend it on is unchanged apart from NV's lines: their
   qualifying set (live data, techs ignored) is the civilian kit only - missionaries First Aid, Paramedic, Naturalist,
   Repair, Standout / Slob (22 promotions); work boats the same (21); entertainers and troupes that plus the live
   Inspire, Educate and Patriotism / Teach build-ups that were written for them (54). No Combat, Drill, City Raider or
   any other fighting line opens to them (the one exception predates NV: the Aluna Shaman culture unit already
   qualifies for City Garrison I through its own sub-combats). Accept.
2. **NOTE - side effect worth a glance in the game.** A unit that becomes promotion-ready while automated is woken and
   its automation cancelled (`CvUnit::setPromotionReady`, `CvUnit.cpp` 18372-18398, tested every turn). A troupe on
   "Automate Tour" that kept spare experience will therefore stop touring when a later rank's technology arrives
   (Opera, Railroad, Radio). The player's game knows all of them, so new troupes promote at creation and never hit
   this; in a new game it happens at most three times per troupe. No action.
3. **NOTE - the two facts-file corrections are right.** (a) `AI_promotionValue` does value a promotion's
   `PropertyManipulators` - constant sources, `CvPlayerAI.cpp` 27781-27843. (b) At 31711-31713 any promotion the unit
   can acquire is floored at value 1 before the random 0-24, so an "exotic-only" promotion is still taken when nothing
   better is offered; ENGINE_FACTS_R8_UNITS 5.4 ("scores 0 and is never chosen") should say "chosen only when nothing
   scores higher".
4. **NOTE - play.** Effects are small and role-true (+1 move, +20-25 percent work on named terrains, -20 upkeep,
   +1 healed unit, +5 investigation, +1 sight). Strolling Players III and IV give +1 happiness each in the city the
   unit stands in; the city sums every unit on its plot without a cap (5691-5693), so stacked troupes add up - as the
   live Inspire line already allows (+1 at ranks 3, 6, 9); +2 per troupe is small beside a megacity's needs. Constabulary
   also reaches guard / police dogs, the Shaolin Monk and the Inquisitor (they carry LAW_ENFORCEMENT); Wayfinding the
   Scout Mech and Lara Croft - harmless.
5. **NOTE - engine form.** `AIWeightbyUnitCombatTypes`, `TerrainWorks`, `FeatureWorks` are not in the XDR
   `PromotionInfo` declaration but are used by 32 / 14 live promotions and read by the loader; the game does not
   enforce the schema for this file (live core has 1,114 order deviations) - no action.
6. **NOTE - facts (all 36 texts read; well over a third checked).** Ashoka's Rock Edict 13 and its five kings; Columba
   563, Aidan 635 and Bede (paraphrased); Ricci 1598 / 1601 / 1602; Vivekananda 1893 / 1897; Via Appia 312 BC and Horace
   Satires 1.5; Barton Aqueduct 17 July 1761; Chat Moss 1830; Culebra Cut slides and 20 May 1913; Sakitari Cave hooks;
   the Pharos and Sostratus; Red Bay and the San Juan (1565, World Heritage 2013); Challenger 1872-1876, 8,184 m on
   23 March 1875; Nabataea annexed AD 106; Medici bank 1397; Ideal X 26 April 1956; Inchtuthil; Larrey's flying
   ambulances; Nightingale at Scutari; Carter Harman April 1944; Artists of Dionysus and the Delphic decree; I Gelosi
   1577; Jenny Lind's 93 concerts; WSM 28 November 1925; Schoningen, Sibudu, Yellowstone 1872 / 1886 / 1894, the
   Craigheads (both dead); vigiles AD 6; Bow Street 1749-1839; Metropolitan Police 29 September 1829; Detroit radio
   7 April 1928; Pytheas, Ibn Battuta, Magellan / Elcano, GPS 1978 / 1995. Faiths described with respect. No
   quotation; no living person. ASCII only.
