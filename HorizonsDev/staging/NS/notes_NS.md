# Batch NS - space promotions (round 8 "Crescendo")

Author: r8-ns, 2026-11-14. Guide section 7 ("NS - space"), ENGINE_FACTS_R8_UNITS sections 2.2, 3.2, 5, 6, 11.2.
Everything is written by `_work\gen_ns.py` from one table; `_work\verify_ns.py` checks the batch rules.

## Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_NS_CIV4UnitCombatInfos.xml` | 6 unit combats `UNITCOMBAT_HZ_SPACE_*` (Type, Description, Button only - no stats) |
| `Modules\Horizons\Horizons_NS_CIV4PromotionLineInfos.xml` | 6 lines `PROMOTIONLINE_HZ_SPACE_*` |
| `Modules\Horizons\Horizons_NS_CIV4PromotionInfos.xml` | 30 promotions (6 lines x 5 ranks) |
| `Modules\Horizons\zDepend_Horizons_NS_CIV4UnitInfos.xml` | 55 sparse merge entries: `SubCombatTypes` (+ `FormationType` DEFAULT) for the live space units |
| `XML\GameText\Modules\Horizons\Horizons_NS_CIV4GameText.xml` | 72 texts |
| `subcombats_NS.tsv` | published list for batch MS (combats, which unit gets what, the rule for new MS units) |
| `art_NS.tsv` | 36 `promo` buttons (6 combat emblems, 30 rank emblems) |

## What was made

### Unit combats

| Type | name | carried by |
|---|---|---|
| UNITCOMBAT_HZ_SPACE_HULL | Space Hull | every spacecraft (armed or not); never surface units or infantry |
| UNITCOMBAT_HZ_SPACE_ESCORT | Space Escort | light armed hulls (Patrol Corvette; MS escorts, interceptors, probes, police cutters) |
| UNITCOMBAT_HZ_SPACE_CAPITAL | Space Capital Ship | heavy armed hulls (Attack Ship, Cislunar Invasion Force, Interstellar Invader, Assault Lander; MS monitors, flagships) |
| UNITCOMBAT_HZ_SPACE_CARRIER | Space Carrier | carriers and fleet tenders - no live unit; only MS's carrier / repair tender / hospital ship |
| UNITCOMBAT_HZ_SPACE_CIVIL | Civil Spacecraft | 40 unarmed hulls: settler ships, seed ships, liners, worldships, freighters, space work craft, Zero-G Acrobats |
| UNITCOMBAT_HZ_SPACE_INFANTRY | Space Infantry | the 9 space infantry / habitat defenders (P2K + Titan Infantry, Swarm Guardian) |

Skipped on purpose (surface units, no spaceship sub-combat): Lunar Rover, Martian / Venus Settler, Martian / Venus /
Lunar Worker, Lunar Bulldozer. Three merged units are GALACTIC-only and can never be trained on the Sol map (Interstellar
Invader, Worldship Defender, Bracewell Probe) - merged anyway for consistency, harmless.

### Lines (each 5 ranks; ranks I-II need no tech; tech of ranks III-V below)

| line | qualifies | effect per rank (I / II / III / IV / V) | techs III / IV / V |
|---|---|---|---|
| Gunnery | ESCORT, CAPITAL, CARRIER (not PACIFIST) | iAttackCombatModifierChange 10/10/10 (+1 chance first strike)/10/15 (+1 first strike) | Solar Ordnance x133 / Fusion Spacecraft x138 / Weaponized Antimatter x145 |
| Evasion | same | iWithdrawalChange 10/10/10/10/15 | Frictionless Flight x128 / Beamed Propulsion x130 / Gravity Control x143 |
| Point Defense | same | iDefenseCombatModifierChange 10 + iCollateralDamageProtection 10 per rank; V: 15 + 15 (review fix 2: total 55, like Drill) | **Directed-Energy Deflection (r8 CR)**, fallback Advanced Shielding x129 / Planetary Defenses x131 / Weaponized Gravity Fields x144 |
| Boarding | INFANTRY, CAPITAL (not PACIFIST) | iCityAttack 10 + iCityDefense 10 per rank, capture resistance +10 on II, IV, V; V: 15 + 15 (review fix 1: NO capture chance - `Assets\Python\DancingHoskuld\CaptureSlaves.py` would spawn an Earth-only captive in space, stranded for good) | Warmachines x116 / Advanced Warmachines x129 / Megastrong Alloys x146 |
| Long Patrol | HULL (civil included) | sight +1 / upkeep -10 percent / moves +1 / sight +1 and upkeep -10 / moves +1 | **Cycler Orbits (r8 CV)**, fallback Orbital Megastructures x127 / Nuclear Pulse Propulsion x134 / Antimatter Rockets x144 |
| Damage Control | HULL | friendly heal +10 / neutral heal +10 / enemy heal +10 / self-heal +5 and same-tile heal +10 / all three heals +10 | **In-Space Assembly (r8 CV)**, fallback Orbital Megastructures x127 / Self-Replicating Machines x133 / Molecular Assembly x141 |

Balance thinking: the space warships have strength 150-180 and today qualify for ONE promotion (facts 3.2 trap 9). A full
Gunnery line is +55 percent attack only, Point Defense +55 percent defense only - comparable to the five Combat ranks
(+10 percent each, both ways) that every Earth unit gets, but split by role. The sub-combats carry no stats, so adding them
changes nothing except which promotions a unit may take (and which free grants NT's traditions can aim at).

## Engine facts used (read in `HZ\engine\c2c\Sources`)

* Merge entries unite `SubCombatTypes`: `CvUnitInfo::copyNonDefaults` calls `CopyNonDefaultsFromVector(m_aiSubCombatTypes, ...)`
  (`CvUnitInfo.cpp` 5539), which pushes every element the other list lacks (`CvXMLLoadUtility.h` 679-691). Merge itself:
  `CvXMLLoadUtilitySet.cpp` 1631-1643. The union is order-independent, so it does not matter whether
  `zDepend_Horizons_NS_...` loads before or after `Horizons_UN_...` / `Pepper2000` (no pack unit was merged from a zDepend
  file before; P2K units were, by OT - RUN).
* Lost tags: none of the 55 live entries has `CivilizationNames`, `ExtraHoverText`, `iAttackCombatModifier` or
  `iDefenseCombatModifier` (the generator scans the live entries and would restate them verbatim); `FormationType`
  restated as `FORMATION_TYPE_DEFAULT` on all (OT pattern).
* Promotion tags: all read by `CvPromotionInfo::read` (`CvInfos.cpp` 4746-4929) and all used by at least 11 live
  promotions (validator accepts the tag paths). AI: every rank carries at least one effect scored by
  `CvPlayerAI::AI_promotionValue` (combat-modifier blocks at `CvPlayerAI.cpp` 31581-31621, city attack 30591, capture
  30657, collateral protection 30705, upkeep 28947 (negative = good), plus moves / visibility / heals / withdrawal /
  first strikes) - so no `AIWeightbyUnitCombatTypes` needed. Note: the function runs well past line 29621 (the facts
  file's range ends early; the combat-percent block is at 29756).
* `iSelfHealModifier` is added flat to the heal rate (`CvUnit::healRate`, `CvUnit.cpp` 7342-7344); live values 1-5, so
  rank IV uses 5.
* Promotion text: the pedia page and the hover both show `getPromotionHelp`, which appends the promotion's `<Help>`
  (`CvGameTextMgr.cpp` parsePromotionHelpInternal, ~15074-15077); no live promotion has `<Civilopedia>` and the pedia never
  reads it (`Assets\Python\Screens\Pedia\PediaPromotion.py` 144-145). So the guide's `_PEDIA` paragraph is wired as
  `<Help>TXT_KEY_PROMOTION_HZ_..._PEDIA</Help>`: rank I holds the history paragraph of the line, ranks II-V one sentence
  each (to keep the hover short). Unit combats: `setUnitCombatHelp` shows no Help / Civilopedia - Description only.

## Facts and sources (rank I texts)

| text | fact | source |
|---|---|---|
| Gunnery I | rangekeepers tracked, predicted, corrected for wind / barrel wear; US Navy's first rangekeeper deployment on USS Texas (BB-35) in 1916 | en.wikipedia.org/wiki/Rangekeeper ("The US Navy's first deployment of a rangekeeper was on the USS Texas (BB-35) in 1916.") |
| Evasion I | NASA counted 32 ISS debris avoidance maneuvers from 1999 to the end of 2022 | NASA Orbital Debris Quarterly News, Dec 2022, as reported by space.com ("How often does the International Space Station have to dodge space debris?"); later private tallies higher (37, 39), hence "to the end of 2022" |
| Point Defense I | Phalanx CIWS by General Dynamics Pomona Division; prototype evaluated on destroyer leader USS King 1973; first full fit USS Coral Sea 1980 | en.wikipedia.org/wiki/Phalanx_CIWS |
| Boarding I | corvus, Roman boarding bridge with iron spike, First Punic War, Battle of Mylae 260 BC, described by Polybius | en.wikipedia.org/wiki/Corvus_(boarding_device) |
| Long Patrol I | Valeri Polyakov (physician; died 7 Sep 2022), 437 days on Mir, 8 Jan 1994 - 22 Mar 1995, record single stay, to learn how the body responds on long missions to Mars | en.wikipedia.org/wiki/Valeri_Polyakov |
| Damage Control I | Skylab lost micrometeoroid shield and one main solar panel at launch (14 May 1973), debris jammed the other; first crew deployed a parasol sunshade through the scientific airlock; 7 June 1973 EVA freed the stuck panel | en.wikipedia.org/wiki/Skylab, en.wikipedia.org/wiki/Skylab_2 |

No living persons are named (Skylab crew left unnamed on purpose; Polyakov died 2022). No quotations.

## Validation (last runs)

Review `content\r8\review\REVIEW_NS.md` (r8-rev-units): accepted with 2 fixes, both applied 2026-11-14 (Boarding: capture
chance -> capture resistance, rank II text rewritten; Point Defense collateral protection 10/10/10/10/15);
`UNIT_ENERGY_ENTITY` (Energy Swarm) added to the skipped list. After the fixes: `validate_r8.py staging\NS` ->
`ERRORS: 0 WARNINGS: 0`; hz_validate and verify_ns as below (unchanged counts).

* `python HZ\tools\hz_validate.py HZ\staging\NS`: `ERRORS: 199 WARNINGS: 14`. ALL errors are of two kinds the brief
  says to list and accept:
  1. the validator has no kind for `*_CIV4UnitCombatInfos.xml` / `*_CIV4PromotionLineInfos.xml` (WARN "file name does not
     match any known kind"), so every `UNITCOMBAT_HZ_SPACE_*` / `PROMOTIONLINE_HZ_SPACE_*` reference is "unknown
     identifier" (196 errors) and their 12 text keys "not referenced" (WARN). The game loads both kinds from modules
     (facts 5.1 / 6: TB and Cultures precedents, `CvXMLLoadUtilitySet.cpp` 817-842).
  2. three round-8 technologies of the draft (`TECH_HZ_DIRECTED_ENERGY_DEFLECTION`, `TECH_HZ_CYCLER_ORBITS`,
     `TECH_HZ_IN_SPACE_ASSEMBLY`) are not yet in the tool's plan.
  No other error: tag paths, Types, texts, techs all accepted.
* `python _work\verify_ns.py`: `verify_ns: 0 errors, 1 warnings` - the warning: no live unit carries
  `UNITCOMBAT_HZ_SPACE_CARRIER` (MS's carrier and tenders will).

## Open / for the coordinator

1. **Round-8 techs**: three rank-III gates use draft techs. If the architect drops or renames one, fix the name in
   `gen_ns.py` or set `USE_R8_TECHS = False` (live fallbacks, checked by verify_ns) and re-run.
2. **MS** must put the sub-combats into its own units (rule in the last row of `subcombats_NS.tsv`); and, I recommend,
   also `UNITCOMBAT_HEALS_AS_SPACECRAFT` etc. by copying a P2K civil hull's list - the live combat hulls have NO
   sub-combats at all. Whether MS warships should also get `UNITCOMBAT_COMBATANT` (opens the generic Combat / Drill
   lines) is MS's call; NS deliberately does not add it to live units.
3. **NT** may aim tradition grants at `UNITCOMBAT_HZ_SPACE_HULL` / `_INFANTRY` for the Fleet of Sol veteran lines.
4. **Validator**: needs the two new kinds (r8-tools-val).
5. **Shared merges with MS** (r8-ms, 2026-11-14): `zDepend_Horizons_MS_CIV4UnitInfos.xml` merges `UnitUpgrades` into six of
   the same units (Cislunar Invasion Force, Patrol Corvette, Attack Ship, Assault Lander, Cislunar / Deep Space
   Infantry). The NS entries never restate `UnitUpgrades`, and both batches restate `FormationType` as DEFAULT. Chained
   sparse merges keep both lists (each is a union by `copyNonDefaults`). MS units reference the four Types
   `UNITCOMBAT_HZ_SPACE_ESCORT / _CAPITAL / _CARRIER / _INFANTRY` in `UnitCombatMods`: the six NS Type names are frozen.
6. **Game tests** (facts 12 test 4): a P2K Attack Ship in an old save shows the new sub-combats in its pedia / hover,
   gains XP and offers Gunnery I / Evasion I / Point Defense I / Boarding I / Long Patrol I / Damage Control I; an AI
   space warship picks a rank; `zDepend` merges on pack units (first time) keep the units' other tags (e.g. Patrol
   Corvette's strength, the worldships' Actions) - check one pack unit's pedia after install.
