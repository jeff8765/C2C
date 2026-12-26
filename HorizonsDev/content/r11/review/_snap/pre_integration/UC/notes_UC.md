# Batch UC (round 11 "Grandeur") - unit lines, Renaissance to Industrial

Author r11-ub (one author for UB and UC, DECISIONS_R11 7.1), 2026-11-28. Plan: `content\r11\units\UNITS_PLAN_R11.tsv`
rows `batch` = UC (14 slots), with `UNITS_BRIEF_NOTES_R11.md`, `LINES_R11.md` and DECISIONS_R11 7. Generator
`_work\gen_uc.py` (ONE table: every name, number and text; the same code as `gen_ub.py` around its own table). All 14
planned slots are written; none dropped.

Files: `Modules\Horizons\Horizons_UC_CIV4UnitInfos.xml` (14 units), `Horizons_UC_CIV4ArtDefines_Unit.xml` (14 defines),
`zDepend_Horizons_UC_CIV4UnitInfos.xml` (13 merge entries = upgrade edges from live units),
`XML\GameText\Modules\Horizons\Horizons_UC_CIV4GameText.xml` (30 keys: 14 names + 14 pedias + 2 Help), `art_UC.tsv`
(14 icons). Tools in `_work`: `livexml_uc.py`, `cols_uc.py`, `gen_uc.py`, `diff_uc.py` -> `diff_uc.txt`,
`role_scan_uc.py` -> `role_scan_uc.txt`, `verify_uc.py`, `peek_uc.py`, `tags_uc.py`, `units_UC.tsv`, `factcheck_UC.md`.

## 1. The list (names through `tools\names_r11.py --mine UC` / `--batch UC`: 0 clashes)

Columns on the ROUND-11 grid (`content\r11\weave\grid_after.tsv`).

| slot | Type | name | kind | technology (x, round-11 grid) | upgrades from -> to |
|---|---|---|---|---|---|
| UC01 | UNIT_HZ_PETARDIERS | Petardiers | demolition (siege) | TECH_GUNPOWDER (62) | Ancient Flamethrower, Siege Miners -> Sappers + Flame Pioneers |
| UC02 | UNIT_HZ_SEA_SOLDIERS | Sea Soldiers | marine infantry | TECH_NAVAL_TACTICS (67) | Epibatai (batch UB) -> Naval Brigade |
| UC03 | UNIT_HZ_NAVAL_BRIGADE | Naval Brigade | marine infantry | TECH_SCREW_PROPELLER (80) | Sea Soldiers -> Marine |
| UC04 | UNIT_HZ_VETERINARY_SURGEONS | Veterinary Surgeons | veterinary | **TECH_HZ_VETERINARY_SCHOOLS (73)**, draft tech adopted (live fallback TECH_ENLIGHTENMENT) | Field Veterinarian -> Medical Veterinarian |
| UC05 | UNIT_HZ_MILLWRIGHTS | Millwrights | repair | TECH_HZ_ATMOSPHERIC_ENGINE (71) | Gear Mechanic -> Machinist |
| UC06 | UNIT_HZ_PALACE_GUARD | Palace Guard | imperial guard | TECH_IMPERIALISM (85) | Renaissance Imperial Guard -> Modern Imperial Guard |
| UC07 | UNIT_HZ_SECRET_SERVICE_AGENTS | Secret Service Agents | spy (human only) | TECH_HZ_SECRET_SERVICES (88) | Agent -> Special Agent |
| UC08 | ~~UNIT_HZ_BOOTLEGGERS~~ | DROPPED in review | criminal | was TECH_MOTORSPORTS (88) | a weaker copy of the live Mobster Car (x87) |
| UC09 | UNIT_HZ_SAFARI_OUTFIT | Safari Outfit | hunter | TECH_HZ_PACKAGE_TOURS (89) | Market Hunters -> Wildlife Capture Team |
| UC10 | UNIT_HZ_RIFLE_GRENADIERS | Rifle Grenadiers | grenade | TECH_NITROGLYCERIN (83) | Grenadier -> Modern Grenadier |
| UC11 | UNIT_HZ_ROCKET_TROOP | Rocket Troop | siege | **TECH_HZ_WAR_ROCKETS (76)**, adopted at the review's re-run (the plan now holds it) | - -> Light Artillery |
| UC12 | UNIT_HZ_STEAM_SHOVEL_CREW | Steam Shovel Crew | worker | TECH_HZ_OPEN_PIT_MINING (91) | Industrial Era Worker -> Modern Era Worker |
| UC13 | UNIT_HZ_OPERA_COMPANY | Opera Company | performers | TECH_HZ_OPERA (63) | Entertainer, Kuba Mask Dancers -> Vaudeville Troupe |
| UC14 | UNIT_HZ_MAXIM_GUN_SECTION | Maxim Gun Section | machine gun (siege class) | TECH_IMPERIALISM (85) | Gatling Gun -> Trench Machine Gun |

Counts by era of the technology: Renaissance 5 (Petardiers, Sea Soldiers, Veterinary Surgeons, Millwrights, Opera
Company), Industrial 9. Kinds: marines 2, siege 3, grenade 1,
guard 1, spy 1, criminal 1, hunter 1, veterinary 1, repair 1, worker 1, performers 1.

## 2. Method, and every difference from the clone (`_work\diff_uc.txt`; justified here)

As UB (notes_UB 2): deep copy of the merged live clone; Type, texts, `MapCategoryTypes` EARTH, `UnitUpgrades` = the
plan's targets, `ObsoleteTech` = the first target's technology, `PrereqTech` (7.2), cost / strength / power, mesh groups
of the art donor with the own define in group 0, role union with every live source's `UnitAIs` (and with the Epibatai
read from staging\UB). The merge writer skips sources that are not live (Epibatai: batch UB carries that edge in its own
`UnitUpgrades`). Per unit:

- **Petardiers**: model of the Siege Miners (plan); `iBombardRate` 18 (the Siege Miners' bombard: role union; the
  Sappers keep it), `iCityAttack` 20 -> 50, + the Siege Miners' AIs; `BonusType` sulphur instead of tar (a gunpowder
  charge; the Sappers need sulphur too); `iPower` 40 (set: scaled it would be 149). Two targets as planned.
- **Sea Soldiers / Naval Brigade**: `FreePromotions` PROMOTION_AMPHIBIOUS (the Marine's); Sea Soldiers + ATTACK_CITY of
  the Epibatai; Naval Brigade `DefaultUnitAI` CITY_DEFENSE -> ATTACK (the Marine's) and + the Sea Soldiers' AIs.
- **Veterinary Surgeons**: heal animals 15/2, people 7 (Field Vet 13/1, 6; Medical Vet 17/3, 8), disease -7/-3 (-6/-3;
  -8/-4); `PrereqOrBuildings` + the Veterinarian (the target's building) beside the Field Hospital / megacomplex.
- **Millwrights**: repair mechanical 15/2, aircraft 4 (Gear Mechanic 13/1, 3; Machinist 17/3, 6). Gates as the clone.
- **Palace Guard**: `PrereqBonuses` ammunition instead of sulphur (its target's); palace and Monarchy gate kept.
- **Secret Service Agents**: `Help` (human-only spy, brief notes 1.8).
- **Bootleggers**: `iMoves` 4 -> 5 (fast cars; a sidegrade of the Mobster Car of x87: faster, weaker, cheaper); crime
  +45/+22 (Thug +40/+20, Mobster Car +50/+25). One SpecialCargo, the clone's (PEOPLE; brief notes 1.2).
- **Safari Outfit**: numbers only (the clone's Help dropped, as every clone Help).
- **Rifle Grenadiers**: `BonusType` ammunition instead of sulphur (its target's; a rifle-launched round); `iPower` 48.
- **Rocket Troop**: `iMoves` 1 -> 2 (horse artillery; its target the Light Artillery has 2); model of the Ancient
  Rocketeer (plan); combat class SIEGE of the Heavy Cannon clone (plan), its forge / iron / sulphur gates kept.
- **Steam Shovel Crew**: `iWorkRate` 300 -> 325 (Modern Era Worker 350).
- **Opera Company**: keeps the Entertainer's Entertain action (`<Actions>`); education +3 -> +4 (Kuba 5, Vaudeville 4);
  `Help` explaining the action as the Vaudeville Troupe's does.
- **Maxim Gun Section**: numbers only.

Art: copies of the donors' live defines, own Button and `fScale` 1.0-1.1. No re-skins.

## 3. Numbers

Plan values except:

| unit | plan | staged | why |
|---|---|---|---|
| Petardiers | s18 c420 | s17 c400 | s18 would equal its first target the Sappers (s18) |
| Sea Soldiers | s21 c400 | s21 c420 | 0.0525 per hammer above 1.05 x the Naval Brigade's 0.0483 |
| Rocket Troop | s26 c600 | s24 c650 | 0.0433 per hammer above 1.05 x the Light Artillery's 0.0361 |

Live median cost of generic land units within two columns: in `units_UC.tsv`; combat units 0.85-1.3 x of it.

## 4. Sources (web check 2026-11-28 in `_work\factcheck_UC.md`; "web" = English Wikipedia extract fetched directly)

- `UNIT_HZ_PETARDIERS`: brass or iron bell, 2-3 kg of powder, slow match, the madrier, Hamlet's "hoist with his own
  petard" - web ("Petard"); Cahors, May 1580, Henry of Navarre, street fighting - from memory (standard; Sully's memoirs).
- `UNIT_HZ_SEA_SOLDIERS`: Companias Viejas del Mar de Napoles 1537 under Charles V - web ("Spanish Navy Marines");
  Maritime Regiment of Foot, Admiral's Regiment, 28 October 1664 - web ("Royal Marines"); Regiment de Marine 10 December
  1665, raid on the Medway June 1667 - web ("Netherlands Marine Corps").
- `UNIT_HZ_NAVAL_BRIGADE`: William Peel, naval brigade in the Crimea, HMS Shannon's brigade, wounded at the relief of
  Lucknow - web ("William Peel (Royal Navy officer)"); Sevastopol 1854-55 batteries, the Ganges, South Africa and
  Ladysmith, Peking 1900, the field gun competition - from memory.
- `UNIT_HZ_VETERINARY_SURGEONS`: Bourgelat, head of the Lyon academy of horsemanship, Lyon 1761, Alfort 1765, against
  the cattle plague - web ("Claude Bourgelat"); London Veterinary College 1791 and its graduates with the cavalry - from
  memory.
- `UNIT_HZ_MILLWRIGHTS`: Smeaton the first self-styled civil engineer, the 1759 paper on water and wind - web ("John
  Smeaton"); overshot about twice as efficient as undershot, Brindley and the Bridgewater Canal (1761), Fairbairn's
  apprenticeship - from memory.
- `UNIT_HZ_PALACE_GUARD`: Guards Corps garrisoned in Berlin and Potsdam, Koniggratz 1866 - web ("Prussian Guards");
  Saint-Privat 18 August 1870 heavy losses, Preobrazhensky and Semyonovsky regiments - from memory.
- `UNIT_HZ_SECRET_SERVICE_AGENTS`: Secret Service Bureau 1 October 1909, Cumming signing "C" in green ink, MI6 name
  about 1920 - web ("Secret Service Bureau"); Kell for home security, Okhrana foreign agency in Paris from 1883 - from
  memory.
- `UNIT_HZ_BOOTLEGGERS`: Eighteenth Amendment in force January 1920, Twenty-first December 1933, Capone, moonshine
  runners and stock-car racing organised nationally in 1948 - from memory (standard; no page fetched).
- `UNIT_HZ_SAFARI_OUTFIT`: Swahili safari = journey, Roosevelt's safari 1909-1910 - web ("Safari"); Uganda Railway at
  Nairobi 1899, Smithsonian sponsorship, photographic safaris after 1945 - from memory.
- `UNIT_HZ_RIFLE_GRENADIERS`: Hale's rod grenade patented 1908, the V-B grenade of Viven and Bessieres fired with a
  standard cartridge - web ("Rifle grenade"); 1916 and the bullet passing through - from memory.
- `UNIT_HZ_ROCKET_TROOP`: Mysore rockets as the model, Congreve at the Woolwich laboratory from 1804, 6-32 pounders,
  about 300 rockets among 14,000 missiles at Copenhagen 1807, Bogue's rocket brigade at Leipzig 18 October 1813
  against Paunsdorf, effect on men and horses - web ("Congreve rocket").
- `UNIT_HZ_STEAM_SHOVEL_CREW`: Otis patent 1839, 102 steam shovels at Panama - web ("Steam shovel"); Bingham Canyon
  in production since 1906, largest man-made excavation - web ("Bingham Canyon Mine"); crew roles, Culebra Cut - memory.
- `UNIT_HZ_OPERA_COMPANY`: Teatro San Cassiano 1637, first public opera house - web; Rinaldo 1711, castrati, impresarios
  - from memory.
- `UNIT_HZ_MAXIM_GUN_SECTION`: invented 1884, recoil operation, 600 rounds a minute - web ("Maxim gun"); Omdurman 2
  September 1898, about 12,000 Mahdists killed, 47 of Kitchener's force - web ("Battle of Omdurman"); sections of two
  guns - from memory.

## 5. Gates of every new upgrade edge (DECISIONS_R11 7.4; `_work\role_scan_uc.txt` lists all 28 edges; Epibatai ->
Sea Soldiers is in UB's scan)

11 edges without an extra gate on the target; 17 where the target needs something the source lacks, so the source stays
trainable there longer (never hidden earlier):
- Round-11 units' own gates: Siege Miners / Ancient Flamethrower -> Petardiers (sulphur), Field Vet -> Veterinary
  Surgeons (the building list), Renaissance Imperial Guard -> Palace Guard and Grenadier -> Rifle Grenadiers
  (ammunition), Thug -> Bootleggers (the Mobster Car's automobiles, ammunition, tires, petroleum and Mob Storefront).
- Gates of the live targets, as on the live edges: Petardiers -> Sappers (iron, sulphur) / Flame Pioneers (chemicals,
  petroleum), Sea Soldiers -> Naval Brigade (ammunition), Naval Brigade -> Marine, Millwrights -> Machinist (parts,
  tools, parts maker list), Veterinary Surgeons -> Medical Vet (pharmaceuticals, Veterinarian), Rocket Troop -> Light
  Artillery (ammunition, ammunition works), Maxim -> Trench MG (ammunition), Bootleggers -> Robber (pawn shop), Secret
  Service Agents -> Special Agent (Intelligence Agency), Safari Outfit -> Wildlife Capture Team (pharmaceuticals).

## 6. Checks (last run 2026-11-28)

- `python tools\names_r11.py --batch UC`: 14 entries, 0 clashes.
- `python tools\validate_r11.py staging\UC`: `ERRORS: 0  WARNINGS: 0` (13 R11-CUT exemptions X4).
- `python _work\role_scan_uc.py`: `RESULT: 28 edges, 0 with a role lost, 0 with a target not later, 0 hidden-line
  faults`; 3 losses inherited from the live line (Petardiers -> Sappers COLLATERAL and -> Flame Pioneers bombard: the
  other target keeps each; Maxim -> Trench MG ATTACK_CITY, COLLATERAL as Gatling -> Trench MG); Thug -> Bootleggers is
  an optional edge (Thug keeps its Street Gang target, hidden at the same column; its captive cargo is not carried over -
  one SpecialCargo, the clone's). All 13 merged live sources hide at the same column as before.
- `python _work\verify_uc.py`: `VERIFY UC: 0 errors, 0 warnings`.
- The role scans of both batches gained one rule (UB's copy too): a role an edge drops counts as kept when ANOTHER
  upgrade target of the same source keeps it (the source hides only when all its targets are available).

## 7. Open / unsure

1. Rocket Troop is PROVISIONAL on TECH_MILITARY_SCIENCE (x79) until TECH_HZ_WAR_ROCKETS enters the plan; with no
   source its 7.2 window is (0, x87): it moves to War Rockets automatically if the plan puts it before x87. Re-run
   `gen_uc.py` once `TECH_PLAN_R11.final` exists.
2. Bootleggers (x88) come one column after the Mobster Car (x87, s40 c700) and are weaker: a faster sidegrade by plan;
   a reviewer may prefer to drop the slot or to move it before the Mobster Car.
3. Maxim Gun Section (x85) is one column after the Gatling Gun (x84) on the round-11 grid.
4. Opera Company's Entertain action is the Entertainer's, unchanged (its outcome values not raised); Help describes it
   as the Vaudeville Troupe's Help does - UNVERIFIED wording of what the outcome gives.
5. Merge entries into pack units (Siege Miners MB, Kuba Mask Dancers WC, Market Hunters MC): UNVERIFIED in game, as UB.

## 8. For other batches

- NB: Counter-Battery Fire (Rocket Troop, Maxim), Fire Discipline (Maxim Gun Section), Amphibious Doctrine line (Sea
  Soldiers, Naval Brigade, UD's Expeditionary Marines).
- RV / RE: an opera house wonder is probably live already (Teatro San Cassiano, search first).

## 9. Review (r11-rev-u1, 2026-11-28)

Reviewed and changed through gen_uc.py; details, sources and open items in _work\review_UC.md (it supersedes the
"from memory" lines of section 4 for every claim it names). In short: Bootleggers dropped (one column after the live
Mobster Car, the same gates, promotions, AI role, cargo and target, five strength less and one move more: no role of
their own); the Rocket Troop moved to TECH_HZ_WAR_ROCKETS x76 by the generator's own rule now that the plan holds it;
all 13 pedias re-checked against fetched pages and rewritten where a claim was not carried; the Opera Company's Help
now says that most performances use the company up; ole_scan_uc.py reports windows under 8 columns and
erify_uc.py fails on them.