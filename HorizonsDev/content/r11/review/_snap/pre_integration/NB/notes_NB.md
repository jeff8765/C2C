# Batch NB - new role lines (round 11 "Grandeur")

Author: r11-na (writes NA and NB), 2026-11-28. Generator `_work\gen_nb.py` (ONE table `LINES`; never hand-edit the
XML), checker `_work\verify_nb.py`. Model: batch NV (round 8) for shape; NT for the writer.

## Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_NB_CIV4PromotionLineInfos.xml` | 7 `PROMOTIONLINE_HZ_<LINE>` |
| `Modules\Horizons\Horizons_NB_CIV4PromotionInfos.xml` | 28 `PROMOTION_HZ_<LINE>1..4` |
| `XML\GameText\Modules\Horizons\Horizons_NB_CIV4GameText.xml` | 63 texts: 7 line names, 28 rank names, 28 `_PEDIA` paragraphs (on `<Help>`) |
| `promos_NB.tsv` | the made-things table (promotion, name, line, rank, technology, who, effect) |
| `art_NB.tsv` | 28 `promo` buttons `hz_promo_<line><n>` (one emblem per line, rank as gold pips) |

Last lines: `validate_r11.py staging\NB` -> `ERRORS: 0  WARNINGS: 0`; `verify_nb.py` -> `7 lines, 28 promotions,
63 texts; 0 errors`; `names_r11.py --batch NB` -> 0 clashes.

## The list (7 lines x 4 ranks; post-weave columns from `content\r11\weave\grid_after.tsv`)

| line | who (live units) | I | II | III | IV |
|---|---|---|---|---|---|
| Stratagems | melee, archer, throwing, mounted (733) | Military Treatises (r11, 44; fallback Military Training): +10 withdrawal | Feudalism (49): +10 city attack | Chivalry (55): +1 chance first strike | Leadership (63): +5 percent strength |
| Counter-Battery Fire | siege, rocket launcher (74) | Military Science (79): +15 vs siege and rocket artillery | Radio (88): +1 sight | Electronics (100): +15 vs siege and rocket artillery | Computer Networks (109): +1 chance first strike |
| Horse Care | mounted (278) | Cavalry Tactics (67): +10 heal friendly | Veterinary Schools (r11, 73; fallback Military Tradition): +10 heal neutral | Military Science (79): +10 heal enemy | Medicine (84): +10 withdrawal |
| Replenishment at Sea | the five ship combats (126) | Naval Tactics (67): +5 heal neutral | Steam Power (79): +5 heal enemy | Logistics (101): +5 neutral, +5 enemy | Satellites (107): +5 neutral, -10 percent upkeep |
| Night Operations | strike teams, recon (63) | Guerrilla Warfare (99): +10 withdrawal | Electronics (100): +10 percent attack | Laser (107): +1 chance first strike | Stealth (121): +10 withdrawal, +5 percent attack |
| Electronic Warfare | eight aircraft combats, helicopters (51) | Electronics (100): +5 evasion | Computer Science (103): +5 evasion | Stealth (121): +10 evasion | Military Robotics (134): +10 evasion |
| Diplomatic Protocol | diplomats, executives (58) | Diplomacy (38): -20 percent upkeep | Court Ceremonial (r11, 45; fallback Philosophy): +25 capture resistance | Nationalism (72): +1 move | Globalization (103): +25 capture resistance, -10 percent upkeep |

Every rank-I technology is at live column 25 or later (Diplomacy, the earliest, is live column 35 / post-weave 38).
The three round-11 technologies are in `TECH_PLAN_R11.tsv` today; if the plan drops one, the generator prints
`FALLBACK: ...` and uses the live technology, which keeps the climb (checked by verify rule 2).

## Why these roles (what the live game and rounds 8-10 serve badly)

Live lines and NV / NS were read (`CIV4PromotionLineInfos.xml`, 334 lines + NS NT NV). Not served or barely:
* **Pre-gunpowder tactics** beyond the generic Combat / Drill / Shock lines - the Sword thread's scouts and RW's
  notes ask for Stratagems (Frontinus).
* **Artillery against artillery**: Barrage / Accuracy give collateral and bombard; nothing makes a gun better
  against guns (UNITS_BRIEF_NOTES idea 13).
* **Care of horses**: the healers' First Aid (Animals) line heals OTHER units; nothing lets mounted units keep
  themselves fit (idea 11; the Saddle thread's Veterinary Schools).
* **Warships far from port**: Repair (Naval) is the repair ships' own line; warships have movement and coastal lines,
  no healing at sea (ideas 18-19; UR notes "Replenishment at Sea" for the tender / fast replenishment ship).
* **Special forces at night**: Ambush / Guerilla / Stealth serve gun and armour units; strike teams and recon
  have no night line (idea 22).
* **Aircraft evasion**: Interception and Air-to-Air are about attacking; evasion comes only from single promotions
  (Top Gun, Improved Radar) (idea 17; UR notes "Electronic Warfare" for the Loyal Wingman).
* **Diplomats and company executives**: the live Silver Tongue line carries no effect tags; executives have no line.
Dropped ideas, with reason: Point Defence (live Air Defense serves steam/diesel/nuclear ships), Hedgehog / Square
(live Formation, +20/25/30 vs mounted for melee, gun, mounted), Amphibious Doctrine (live Coastal Assault), Rules of
Ranging (Woodsman / Guerilla / Ambush), Desert Navigation (Warmth), Field Surgery (First Aid People, NV Triage),
Signals (land military are the best-served role), Vacuum Training (NS's space lines).

Planned round-11 units (`UNITS_PLAN_R11.tsv`) that these lines reach through their clones' combats: special forces
(UB / UD / UM skirmisher-special forces -> Night Operations when cloned from strike teams or recon), the mounted
regiments of UM (Horse Care, Stratagems), the warships, tender and support ships of UR (Replenishment), UR's air
units (Electronic Warfare), UC / UE siege (Counter-Battery Fire), UB / UE spies are NOT reached (spies have the live
Deception / Hide in Shadows lines). Not checked unit by unit: the unit batches are not all staged yet.

## Numbers (live neighbours of the same era; `pvals` over core + modules)

| tag | NB per rank | live single earned promotions |
|---|---|---|
| iWithdrawalChange | 10 | 5-25 (30 x 5, 28 x 10, 11 x 15, 10 x 20); Tactics 15/15/20/20 (commanders) |
| iCityAttack | 10 | 10-33 (City Raider ranks 10-25) |
| iChanceFirstStrikesChange | 1 | 1-2 (Drill II 1 at The Wheel, Drill III 2) |
| iCombatPercent | 5 | Combat I-VI 10 each |
| UnitCombatMods | 15 | Formation 20/25/30 vs mounted, Ambush 20/25/30 vs armour, Barrage 10 |
| iVisibilityChange | 1 | Sentry, Sensors 1 |
| heal friendly / neutral / enemy | 5-10 | 10 most common (10 x friendly, 8 x neutral) |
| iAttackCombatModifierChange | 5-10 | 5-35 (Aggressive 15, Berzerker up to 35) |
| iEvasionChange | 5-10 | 5-10 (Deception 10/10/10 for spies; Top Gun 10; Improved Radar 5) |
| iUpkeepModifier | -10 / -20 | NV Itinerancy III -20, Caravaneer -10 / -20 |
| iCaptureResistanceModifierChange | 25 | 128 live uses; NV Caravaneer 10-15, Itinerancy III 25 |
| iMovesChange | 1 | Navigation 1/1/1, Logistics (spies) 1 |

AI: every rank carries a tag `CvPlayerAI::AI_promotionValue` scores (`CvPlayerAI.cpp` 27146-31724: withdrawal,
city attack, chance first strikes, combat percent, unit-combat modifier, visibility, heals, attack modifier, evasion,
upkeep, capture resistance, moves). The three lines whose effects matter outside combat also carry
`AIWeightbyUnitCombatTypes` (read by tag name, `CvInfos.cpp` 5063; scored at `CvPlayerAI.cpp` 27165-27171): Horse
Care and Replenishment +10, Diplomatic Protocol +20 (as NV). The tag is not in the schema's PromotionInfo sequence;
the generator puts it before `Button`, as the live core and NV do.

## Decisions for the coordinator

1. Rank I lists the line's combats in its own `UnitCombats` (as NV). For DIPLOMAT and EXECUTIVE this switches on
   `CvUnitInfo::canAcquireExperience` (NV notes, engine facts): diplomats and executives will receive the city's free
   experience when built, so they can take a rank or two. Remove the `UnitCombats` block in `gen()` to undo.
2. Diplomats earn little experience by themselves (UNVERIFIED how much a diplomat's mission grants); Diplomatic
   Protocol is mostly reached through free city experience. If that is too little to matter, drop the line (then 6
   lines, 24 promotions - still inside the brief).

## Tests needed in the game

1. The line file loads; the 7 lines show in the pedia with their ranks; the hover shows effects plus the paragraph.
2. A siege unit with Counter-Battery I shows +15 vs siege; an aircraft with Electronic Warfare evades interception
   more often; a ship with Replenishment heals outside its borders.
3. A diplomat built in a city with free experience can take Diplomatic Protocol I.

## Sources (every fact in a text; checked 2026-11-28 - see `_work\factcheck_NB.md`)

* STRATAGEMS 1: Frontinus, governor of Britain about AD 74-78, Strategemata (stratagems of Greek and Roman commanders)
  - en.wikipedia.org/wiki/Sextus_Julius_Frontinus ; en.wikipedia.org/wiki/Strategemata.
* STRATAGEMS 2: Vegetius, Epitoma rei militaris, late 4th or early 5th century, book 4 on sieges (and naval war);
  widely copied in the Middle Ages - en.wikipedia.org/wiki/De_re_militari.
* STRATAGEMS 3: Strategikon, about AD 600, traditionally ascribed to Maurice - en.wikipedia.org/wiki/Strategikon_of_Maurice.
* STRATAGEMS 4: Machiavelli, Dell'arte della guerra, Florence 1521, dialogue, citizen militia - en.wikipedia.org/wiki/The_Art_of_War_(Machiavelli_book).
* COUNTER_BATTERY 1: Lawrence Bragg's sound-ranging section on the Western Front from 1915 (microphone arrays, time
  differences) - en.wikipedia.org/wiki/Artillery_sound_ranging ; en.wikipedia.org/wiki/Lawrence_Bragg.
* COUNTER_BATTERY 2: Royal Flying Corps wireless artillery observation 1914-1915 - en.wikipedia.org/wiki/Royal_Flying_Corps
  (artillery co-operation).
* COUNTER_BATTERY 3: weapon-locating (counter-battery) radar, tracks the projectile and back-computes the firing
  point; fielded widely from the 1970s-80s - en.wikipedia.org/wiki/Counter-battery_radar.
* COUNTER_BATTERY 4: digital fire-direction computers in the 1960s (US Army FADAC) - en.wikipedia.org/wiki/FADAC ;
  en.wikipedia.org/wiki/Fire-control_system.
* HORSE_CARE 1: Federico Grisone, Gli ordini di cavalcare, Naples 1550 - en.wikipedia.org/wiki/Federico_Grisone.
* HORSE_CARE 2: Claude Bourgelat, veterinary school at Lyon (royal decree 1761, opened 1762), Alfort 1765 -
  en.wikipedia.org/wiki/Claude_Bourgelat ; the plan note of TECH_HZ_VETERINARY_SCHOOLS.
* HORSE_CARE 3: the Grande Armee lost almost all its horses in Russia, 1812 - en.wikipedia.org/wiki/French_invasion_of_Russia.
* HORSE_CARE 4: Army Veterinary Corps hospitals in France in the First World War, most animals returned to duty -
  en.wikipedia.org/wiki/Royal_Army_Veterinary_Corps ; en.wikipedia.org/wiki/Horses_in_World_War_I.
* REPLENISHMENT 1: Hawke's close blockade of Brest 1759, victuallers with fresh food and beer; Quiberon Bay 20
  November 1759 - en.wikipedia.org/wiki/Battle_of_Quiberon_Bay ; en.wikipedia.org/wiki/Edward_Hawke,_1st_Baron_Hawke.
* REPLENISHMENT 2: Great White Fleet, sixteen battleships, 16 December 1907 - 22 February 1909, coaled by chartered,
  mostly foreign colliers - en.wikipedia.org/wiki/Great_White_Fleet.
* REPLENISHMENT 3: Service Squadron Ten, Majuro and Ulithi 1944, mobile base and at-sea refuelling -
  en.wikipedia.org/wiki/Service_Squadron_10 ; en.wikipedia.org/wiki/Ulithi.
* REPLENISHMENT 4: fast combat support ships from the 1960s (Sacramento class, 1964), underway and vertical
  replenishment - en.wikipedia.org/wiki/Fast_combat_support_ship ; en.wikipedia.org/wiki/Underway_replenishment.
* NIGHT_OPERATIONS 1: Operation Longcloth, February 1943, Wingate, about 3,000 men, supplied by air, across the
  Chindwin - en.wikipedia.org/wiki/Chindits.
* NIGHT_OPERATIONS 2: image intensifiers, the AN/PVS-2 "Starlight scope" in Vietnam - en.wikipedia.org/wiki/Starlight_scope
  ; en.wikipedia.org/wiki/Night-vision_device.
* NIGHT_OPERATIONS 3: laser-guided bombs first used in combat in Vietnam, 1968; designators carried by ground teams -
  en.wikipedia.org/wiki/Laser-guided_bomb ; en.wikipedia.org/wiki/Laser_designator.
* NIGHT_OPERATIONS 4: Operation Entebbe, night of 3-4 July 1976, about 4,000 km, about 90 minutes on the ground -
  en.wikipedia.org/wiki/Operation_Entebbe.
* ELECTRONIC_WARFARE 1: Window (chaff) first used in the Hamburg raid of 24/25 July 1943 (Operation Gomorrah) -
  en.wikipedia.org/wiki/Chaff_(countermeasure) ; en.wikipedia.org/wiki/Bombing_of_Hamburg_in_World_War_II.
* ELECTRONIC_WARFARE 2: Wild Weasel, from 1965 over North Vietnam, two-seat SAM hunters - en.wikipedia.org/wiki/Wild_Weasel.
* ELECTRONIC_WARFARE 3: Operation Mole Cricket 19, 9 June 1982, Bekaa Valley, drones as decoys, jamming, most Syrian
  SAM batteries destroyed - en.wikipedia.org/wiki/Operation_Mole_Cricket_19.
* ELECTRONIC_WARFARE 4: no factual claim (a description of decoy and escort drones in general).
* PROTOCOL 1: Amarna letters, 14th century BC, Akhetaten, Babylon, Mitanni, Hatti, Assyria; envoys, gifts, long
  stays - en.wikipedia.org/wiki/Amarna_letters.
* PROTOCOL 2: Liutprand of Cremona, embassy to Constantinople 949, Antapodosis: roaring lions, singing birds,
  rising throne - en.wikipedia.org/wiki/Liutprand_of_Cremona.
* PROTOCOL 3: Congress of Vienna regulation of 19 March 1815 on the classes of diplomatic agents and precedence by
  date of arrival - en.wikipedia.org/wiki/Diplomatic_rank.
* PROTOCOL 4: Vienna Convention on Diplomatic Relations, 18 April 1961, Article 29 inviolability; near-universal
  membership - en.wikipedia.org/wiki/Vienna_Convention_on_Diplomatic_Relations.

No quotations. No living persons (Bragg, Wingate, Hawke, Grisone, Bourgelat, Liutprand and Machiavelli are dead;
the Entebbe text names no person).
