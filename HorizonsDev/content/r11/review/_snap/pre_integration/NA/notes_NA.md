# Batch NA - the new traditions (round 11 "Grandeur")

Author: r11-na, 2026-11-28. Generator `_work\gen_na.py` (one table; never hand-edit the XML), checker `_work\verify_na.py`.
Model: batch NT (round 8, `staging\NT`: generator, `capstone_tag_NT.md` for the engine chain FreePromoTypes -> unit).

## Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_NA_CIV4PromotionInfos.xml` | 30 `PROMOTION_HZ_TRADITION_<THREAD>` |
| `XML\GameText\Modules\Horizons\Horizons_NA_CIV4GameText.xml` | 60 keys: name + one-paragraph `_PEDIA` per tradition (used as `Help`, the only route to the pedia - NV notes) |
| `traditions_NA.tsv` | for the thread authors: promotion, capstone, qualifying combats, effect (generated) |
| `art_NA.tsv` | 30 `promo` buttons `hz_promo_tradition_<thread>` |

Last lines: `validate_r11.py staging\NA` -> `ERRORS: 0  WARNINGS: 30` (the 30 warnings are the R11-CUT X3 note
"granted free but never earned" - intended); `verify_na.py` -> `30 traditions, 60 texts; 0 errors, 0 warnings`;
`names_r11.py --batch NA` -> 0 clashes. With NA staged, `validate_r11.py staging\RW` no longer reports
`PROMOTION_HZ_TRADITION_SWORD` unknown (the validator reads every staged batch's Types for cross-batch references;
nothing to teach it).

## The list

30 `PROMOTION_HZ_TRADITION_<THREAD>`, display name "Tradition of the <Thread>" (NT's pattern; RL, RR, RY already
name theirs so). All granted-only: `TechPrereq TECH_DUMMY` (validator exemption R11-CUT X3), not in a line, no
`MinEraType` / options / `iLevelPrereq` (they would block the free grant, NT notes 2-3). "units" = live units that
qualify (primary or sub-combat, `verify_na.py -v`).

| thread | batch | qualifies (units) | effect |
|---|---|---|---|
| SWORD | RW | melee, archer, throwing, gun (763) | +1 chance of a first strike (drill) |
| POWDER | RP | siege, rocket launcher (74) | +5 bombard rate (city defences fall faster) |
| SADDLE | RH | mounted (278) | +10 percent withdrawal |
| CROWN | RC | foot, mounted (956) | +10 revolt protection, +5 percent city defence |
| FORUM | RF | melee, archer, throwing, gun (763) | -10 percent upkeep (citizen soldiers) |
| TREK | RM | settlers (36) | +1 move |
| GUILD | RG | workers, combat workers (38) | +10 percent work rate, -10 percent upkeep |
| BAZAAR | RB | trade, executives (86) | +20 capture resistance, -10 percent upkeep |
| COURIER | RU | diplomats, trade, executives (113) | +1 move |
| JEWEL | RJ | eight aircraft combats (36) | +10 percent experience (decorations) |
| KILN | RK | tracked, wheeled, hi-tech, assault mech, dreadnought (119) | +10 percent strength when defending (ceramic armour) |
| HARBOR | RO | ships (126) | +10 heal in friendly lands (docks) |
| CRADLE | RD | healers (39) | +1 unit healed |
| ALMS | RA | land military (1,081) | +10 heal in enemy lands |
| TOMB | RT | foot, mounted (956) | 5 percent chance to heal the whole stack after a victory |
| FEAST | RE | entertainers (27) | +1 move |
| TONGUE | RL | spies, diplomats, recon, explorers (115) | +10 evasion (spies are caught less often), +5 heal in neutral lands |
| STREET | RY | land military (1,081) | +5 percent city attack, +5 percent city defence |
| NET | RN | ships, work boats (137) | +10 percent withdrawal |
| DOME | RZ | aircraft (36) | +1 air range |
| HELIX | RX | healers (39) | +5 heal on adjacent plots |
| GEAR | RR | gun, siege, wheeled, tracked, robots (444) | -20 percent upgrade cost |
| SCREEN | RV | aircraft, balloons (43) | +1 sight |
| QUEST | RQ | explorers, recon, hunters (85) | double moves on ice, permafrost, tundra |
| BEACON | LB | ships (126) | +10 percent defence on coasts, lakes, lake shores |
| FROST | LF | foot, recon (803) | +10 percent attack on taiga, tundra, permafrost, ice |
| QUANTUM | LQ | submarines, nuclear ships (22) | +10 heal in neutral and enemy lands |
| LEDGER | LE | ships, aircraft (162) | -10 percent upkeep |
| MIRROR | LM | foot, mounted (956) | +10 heal in neutral lands |
| FATHOM | LA | strike teams, recon (63) | amphibious (no penalty attacking from the water) |

## Strength: none stronger than round 8's strongest tradition

Round 8's strongest traditions are ARENA (+5 percent strength, attack and defence, for every foot and mounted unit -
the broadest combat bonus) and the two-effect ones SHADOW (+10 evasion, +10 withdrawal), MINE (+10 city attack, +25
hills work) and BELL. NA's caps (checked by `verify_na.py` rule 5): at most two effect tags; no general strength
(`iCombatPercent` is not used at all); situational modifiers at most 10 (withdrawal, city attack / defence, terrain,
heal, defence-only strength, experience); upgrade discount 20 and capture resistance 20 (live single promotions give
10-50 and 20-30); +1 move only for non-combat units (settlers, couriers' diplomats / trade / executives,
entertainers - NV gives the same at rank I of its civilian lines). The two widest grants, ALMS (+10 heal in enemy
land) and STREET (+5 / +5 in city fights), are each narrower in effect than ARENA's +5 percent in every fight; KILN's
+10 percent when defending is for armour only. Comparable live earned promotions: SWORD = `PROMOTION_DRILL2` (+1
chance first strike, The Wheel); POWDER = live bombard promotions 2-10 (median 5); DOME = `PROMOTION_RANGE1`;
GEAR = `PROMOTION_BUSHIDO3` 10 ... `PROMOTION_HEROIC2` 50.

## Decisions and engine facts (READ in `HZ\engine\c2c\Sources`)

1. The grant chain and the TECH_DUMMY gate are exactly NT's (`staging\NT\capstone_tag_NT.md`, read 2026-11-14 from
   `CvCity::assignPromotionsFromBuildingChecked` and `CvUnit::canAcquirePromotion` / `isPromotionValid`); NA changes
   nothing in it. A unit trained in the capstone's city gets the tradition only if it has one of the listed combats.
2. Every effect tag is scored by `CvPlayerAI::AI_promotionValue` (`CvPlayerAI.cpp` 27146-31724: a grep of the
   `kPromotion.get*/is*` calls lists `getChanceFirstStrikesChange`, `getBombardRateChange`, `getRevoltProtection`,
   `getAirRangeChange`, `getDefenseCombatModifierChange`, `getUpgradeDiscount`, `getVictoryStackHeal`,
   `getNumHealSupport`, `isAmphib`, `getTerrainDoubleMove`, `getTerrainAttackPercent`, `getTerrainDefensePercent` ...).
   For a granted-only promotion the AI's value matters only for the capstone's value (`CvCityAI.cpp` 5153-5163) - the
   AI never chooses a tradition. `iWorkRateModifier` (GUILD) is not scored; GUILD's upkeep cut is.
3. TOMB: `iVictoryStackHeal` is a percent chance, after a victory, to heal every hurt unit of the team on the plot
   (`CvUnit.cpp` 4668-4679, "Field Surgeon Die Roll"). FATHOM: `bAmphib` removes the penalty for attacking from a boat
   onto land (`CvUnit.cpp` 13198). POWDER: `iBombardRateChange` lowers the city's defence modifier per bombard
   (`CvUnit.cpp` 8699).
4. No space combats: capstones stand in Earth cities (as NT, notes "Space units"). QUANTUM's two combats reach 22 live
   units (submarines and nuclear surface ships through their sub-combats).
5. Wheeled sub-combats include some civilians (caravans, ambulances): KILN / GEAR / STREET / ALMS reach them, harmless.

## Open / for the game test

* In game: a unit built in a capstone city gets the tradition; a non-qualifying unit does not; the tradition is never
  offered in the pick list. QUEST's double moves on ice; FATHOM's amphibious attack.
* The art: 30 buttons (`art_NA.tsv`), painted in the art waves.

## Sources (every fact in a text; checked 2026-11-28)

* SWORD: William Louis of Nassau's letter to Maurice of 8 December 1594 proposing the countermarch from Aelian;
  de Gheyn, Wapenhandelinghe van Roers, Musquetten ende Spiessen, 1607 - en.wikipedia.org/wiki/Maurice,_Prince_of_Orange
  ; en.wikipedia.org/wiki/Countermarch ; en.wikipedia.org/wiki/Jacob_de_Gheyn_II.
* POWDER: Orban, the great bombard cast for Mehmed II in the winter of 1452-53 (stone balls of about 600 kg);
  siege 6 April - 29 May 1453 - en.wikipedia.org/wiki/Orban ; en.wikipedia.org/wiki/Fall_of_Constantinople.
* SADDLE: Carrhae 53 BC, Surena, horse archers and cataphracts, camels with spare arrows (Plutarch, Crassus 25), Crassus
  killed - en.wikipedia.org/wiki/Battle_of_Carrhae.
* CROWN: Swiss Guard entered Rome 22 January 1506, 150 men under Kaspar von Silenen, for Julius II; 6 May 1527 sack,
  147 of 189 killed, Clement VII escaped to Castel Sant'Angelo - en.wikipedia.org/wiki/Pontifical_Swiss_Guard.
* FORUM: levee en masse decree of the National Convention, 23 August 1793 (permanent requisition; young men fight,
  married men forge arms and transport provisions, women make tents and clothes and serve in hospitals, old men carried
  to the public squares) - en.wikipedia.org/wiki/Levée_en_masse (paraphrased, not quoted).
* TREK: Oregon / California / Mormon trails from the early 1840s; about 400,000 emigrants; Oregon Trail about 2,170
  miles; four to six months; first transcontinental railroad 1869 - en.wikipedia.org/wiki/Oregon_Trail.
* GUILD: Statute of Artificers 1563, seven years of apprenticeship - en.wikipedia.org/wiki/Statute_of_Artificers_1563.
* BAZAAR: Grand Bazaar of Istanbul, construction begun winter 1455/56 under Mehmed II (the Cevahir Bedesten for
  textiles and valuables), gates closed at night - en.wikipedia.org/wiki/Grand_Bazaar,_Istanbul.
* COURIER: Pony Express 3 April 1860 - October 1861, St. Joseph to Sacramento, stations about 10 miles apart, riders
  75-100 miles, about 1,900 miles in about 10 days, ended by the transcontinental telegraph (24 October 1861) -
  en.wikipedia.org/wiki/Pony_Express.
* JEWEL: Pour le Merite founded by Frederick II in 1740; Boelcke and Immelmann the first aviators to receive it, 12
  January 1916 - en.wikipedia.org/wiki/Pour_le_Mérite.
* KILN: Chobham armour developed in the 1960s at the British tank research centre on Chobham Common, Surrey; ceramic
  tiles in a metal matrix; the name became generic for composite ceramic armour - en.wikipedia.org/wiki/Chobham_armour.
* HARBOR: Portsmouth dry dock of 1495 under Henry VII, the first in Britain - en.wikipedia.org/wiki/HMNB_Portsmouth.
* CRADLE: Foundling Hospital, royal charter 17 October 1739, Thomas Coram (master mariner); Handel's benefit
  performances of Messiah from 1750 - en.wikipedia.org/wiki/Foundling_Hospital.
* ALMS: Solferino 24 June 1859; Dunant, A Memory of Solferino 1862; ICRC founded 1863; First Geneva Convention 22 August
  1864, twelve states - en.wikipedia.org/wiki/Henry_Dunant ; en.wikipedia.org/wiki/First_Geneva_Convention.
* TOMB: Imperial War Graves Commission, royal charter 21 May 1917, Fabian Ware; burial near where they fell, uniform
  headstones, the missing on memorials - en.wikipedia.org/wiki/Commonwealth_War_Graves_Commission.
* FEAST: first Edinburgh International Festival August 1947; eight theatre groups came uninvited - the origin of the
  Fringe - en.wikipedia.org/wiki/Edinburgh_Festival_Fringe.
* TONGUE: Ecole des jeunes de langues founded by Colbert in 1669, dragomans trained in Turkish, Arabic, Persian -
  en.wikipedia.org/wiki/Dragoman ; fr.wikipedia.org/wiki/École_des_jeunes_de_langues.
* STREET: Polybius, Histories 6.27-42 (the Roman camp; 6.41: every man knows his street and place as citizens returning
  to their own city) - penelope.uchicago.edu Polybius book 6 (Paton translation) - paraphrased.
* NET: Royal Naval Patrol Service formed 1939 from Royal Naval Reserve fishermen with trawlers and drifters, depot at
  Lowestoft (Sparrow's Nest), minesweeping and escort - en.wikipedia.org/wiki/Royal_Naval_Patrol_Service.
* DOME: astrodome and bubble sextant of Second World War air navigators - en.wikipedia.org/wiki/Astrodome_(aeronautics)
  ; en.wikipedia.org/wiki/Bubble_sextant.
* HELIX: Landsteiner, ABO blood groups 1901 (Vienna), Nobel Prize 1930; Bernard Fantus, first hospital blood bank,
  Cook County Hospital, Chicago, 1937 - en.wikipedia.org/wiki/Karl_Landsteiner ; en.wikipedia.org/wiki/Blood_bank.
* GEAR: Jefferson to John Jay, 30 August 1785, on Honore Blanc's interchangeable musket locks (fifty locks, pieces taken
  at hazard fitted perfectly) - en.wikipedia.org/wiki/Honoré_Blanc ; founders.archives.gov (Jefferson Papers).
* SCREEN: Nadar's balloon photographs of 1858, the first aerial photographs (lost); the oldest surviving, Boston,
  James Wallace Black and Samuel King, 1860; First World War photo reconnaissance - en.wikipedia.org/wiki/Aerial_photography.
* QUEST: Amundsen's party of five at the South Pole 14 December 1911, dogs and skis; learned from the Netsilik during
  the Gjoa expedition 1903-06; back at Framheim (Bay of Whales) 25 January 1912 - en.wikipedia.org/wiki/Amundsen's_South_Pole_expedition.
* BEACON: first Fresnel lens installed in the Cordouan lighthouse, 1823 - en.wikipedia.org/wiki/Fresnel_lens ;
  en.wikipedia.org/wiki/Cordouan_Lighthouse.
* FROST: Winter War 30 November 1939 - 13 March 1940, temperatures to -40; Suomussalmi 7 December 1939 - 8 January
  1940, ski troops, motti tactics, Soviet 163rd and 44th divisions destroyed - en.wikipedia.org/wiki/Battle_of_Suomussalmi.
* QUANTUM: USS Nautilus, first nuclear-powered vessel, "Underway on nuclear power" 17 January 1955 at Groton; under the
  North Pole 3 August 1958 - en.wikipedia.org/wiki/USS_Nautilus_(SSN-571).
* LEDGER: Samuel Pepys, Clerk of the Acts 1660, Secretary to the Admiralty 1673, lieutenants' examination 1677, his
  study of timber and contracts (Diary) - en.wikipedia.org/wiki/Samuel_Pepys.
* MIRROR: John Pringle, Observations on the Diseases of the Army, 1752; physician-general to the British forces in
  Flanders in the War of the Austrian Succession; hygiene, ventilation - en.wikipedia.org/wiki/Sir_John_Pringle,_1st_Baronet.
* FATHOM: Raid on Alexandria 19 December 1941, six divers of Decima Flottiglia MAS on three human torpedoes, Queen
  Elizabeth and Valiant settled on the harbour bottom; closed-circuit oxygen rebreathers - en.wikipedia.org/wiki/Raid_on_Alexandria_(1941).

No quotations (the levee decree and Polybius are paraphrased; "Underway on nuclear power" is the signal's text). No
living persons.
