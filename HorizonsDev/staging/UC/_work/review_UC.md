# Batch UC - review (r11-rev-u1, 2026-11-28)

Brief: `content\r11\REVIEW_BRIEF_R11.md`; rulings DECISIONS_R11 7 and 10 and the coordinator's task note (Bootleggers).
Every change went through `_work\gen_uc.py`.

## 1. Rebuild and checks

| check | before (author's staged files) | after |
|---|---|---|
| `gen_uc.py` | 14 units, 14 art defines, 13 merge entries (Rocket Troop staged on Military Science x79, PROVISIONAL) | 13 units, 13 art defines, 12 merge entries |
| `names_r11.py --batch UC` | 0 clashes | 0 clashes |
| `validate_r11.py staging\UC` | ERRORS 0 WARNINGS 0 | ERRORS 0 WARNINGS 0 (UB too: 0 / 0) |
| `role_scan_uc.py` | 28 edges, 0 / 0 / 0 | 26 edges, 0 lost / 0 not later / 0 hidden-line faults, **0 windows under 8 columns** (new check) |
| `verify_uc.py` | 0 errors, 0 warnings | 0 errors, 0 warnings |

The plan is not final (no `TECH_PLAN_R11.final`). Since the author's run, `TECH_PLAN_R11.tsv` gained TECH_HZ_WAR_ROCKETS
(x76), and the generator's own 7.2 rule moved the Rocket Troop there (window 11 to the Light Artillery at x87; it was
8 on Military Science). Units on round-11 / pack technologies whose cells may still move: Veterinary Surgeons
(TECH_HZ_VETERINARY_SCHOOLS x73, falls back to Enlightenment), Rocket Troop (War Rockets, falls back to Military
Science x79, window 8), Millwrights (Atmospheric Engine, round 7), Secret Service Agents, Safari Outfit, Steam Shovel Crew
(round 8). **Re-run after the plan is final:** `gen_uc.py`, `role_scan_uc.py`, `diff_uc.py > diff_uc.txt`,
`verify_uc.py`, `validate_r11.py staging\UC` and, because of the Epibatai edge, `role_scan_ub.py` / `verify_ub.py`.

## 2. Rulings applied

**Bootleggers - dropped.** On the new grid they sit at Motorsports x88, one column after the live Mobster Car
(Motorized Transportation x87). Read against the Mobster Car's merged XML they are its copy: the same `BonusType`
(automobiles), `PrereqAndBuildings` (Mob Storefront), `TrainCondition` (ammunition, firearms, tires, petroleum), the same
four free promotions (Commando, Marauder, Looter, Industry Espionage), the same default role (INFILTRATOR), cargo and
upgrade target (the Robber, x99), with strength 35 instead of 40, cost 650 instead of 700, one move more and a little
less crime. Their window (11 columns) is real but runs entirely beside the Mobster Car; one extra move is not a role the
Mobster Car lacks. The Thug's optional edge into them goes with them; the Thug keeps its live target (Street Gang).

**8-column rule:** every UC unit passes on the new grid - Petardiers 20, Sea Soldiers 13, Naval Brigade 20, Veterinary
Surgeons 11, Millwrights 10, Palace Guard 13, Secret Service Agents 12, Safari Outfit 17, Rifle Grenadiers 15, Rocket
Troop 11, Steam Shovel Crew 10, Opera Company 26, Maxim Gun Section 12.

**Role scan on the new grid:** 26 edges, no role lost, every target later, no live source hidden earlier (all 12 merged
live sources hide at the same column as before). 3 losses inherited from the live line: Petardiers -> Sappers
(COLLATERAL) and -> Flame Pioneers (bombard) - each kept by the other target, so the Petardiers hide only when both are
available; Maxim -> Trench Machine Gun (ATTACK_CITY, COLLATERAL), as the live Gatling -> Trench MG edge.

**Gate check** (decision 7.4): the author's gate line per edge is right; three checked by hand against the XML:
- Petardiers -> Sappers: Sappers = `BonusType` iron wares, `PrereqBonuses` sulphur, siege weapons workshop; Petardiers =
  sulphur + workshop. Extra on the target: iron wares (as stated). -> Flame Pioneers: chemicals + petroleum products
  (as stated).
- Sea Soldiers -> Naval Brigade: Naval Brigade = `BonusType` ammunition, `PrereqBonuses` firearms; Sea Soldiers =
  sulphur + firearms. Extra: ammunition (as stated). Naval Brigade -> Marine: the Marine needs firearms + ammunition,
  which the Naval Brigade already needs (the role scan lists it because one is a `BonusType`, the other a
  `PrereqBonuses` entry: no real extra gate).
- Millwrights -> Machinist: Machinist = parts, firearms, tools (`TrainCondition`) and a parts-maker building list;
  Millwrights = steel wares, tools, watchmaker / hypermarket. Extra: parts, firearms and the building list (as stated).

**Epibatai (UB) -> Sea Soldiers: kept.** Both sides are sound: Epibatai window 31 (x36 -> x67), Sea Soldiers window 13,
the target adds sulphur and firearms (the Musketman's gates), the marine line Epibatai -> Sea Soldiers -> Naval Brigade
-> Marine carries the Marine's amphibious free promotion throughout and every step is later and stronger.

**Maxim Gun Section** (open item of the author): x85, one column after the live Gatling Gun (x84) on the new grid, and
better per hammer (30 / 800 against 25 / 770). Not a fault of the hiding rule (the Gatling hides only when the Trench
MG arrives at x97) and the history is right (1862 / 1884), but the Gatling has in practice one column of first choice.
Kept; listed for the coordinator in section 6.

## 3. Merge entries into EARLIER PACK units (never tried in the game) - bench test items

Each restates only `FormationType` = FORMATION_TYPE_DEFAULT; none of the three has `CivilizationNames`,
`ExtraHoverText` or `iAttack/DefenseCombatModifier` (`verify_uc.py` checks this):
1. `UNIT_HZ_SIEGE_MINERS` (batch MB) + `UNIT_HZ_PETARDIERS` - its bombard, art and pedia unchanged; both upgrades listed.
2. `UNIT_HZ_KUBA_MASK_DANCERS` (batch WC) + `UNIT_HZ_OPERA_COMPANY` - check also that its own `<Actions>` (performance)
   survive the merge: an `Actions` list in a sparse merge entry was never tried.
3. `UNIT_HZ_MARKET_HUNTERS` (batch MC) + `UNIT_HZ_SAFARI_OUTFIT` - same test.

## 4. Facts (step 3)

Helper reports for this batch: `research\factfetch\fetch_015_ae9410f9b0.md` (petard, marines, Shannon brigade,
veterinary schools, Smeaton, Secret Service Bureau, Congreve, San Cassiano), `fetch_002_ab3d55a333.md` /
`fetch_012_a36e7f2afd.md` (Mysore rockets, Royal Arsenal). I fetched in addition (English Wikipedia extracts,
2026-11-28): Petard, Hoist with his own petard, Cahors, Naval brigade, Siege of Sevastopol (1854-1855), William Peel
(Royal Navy officer), Claude Bourgelat, Royal Veterinary College, John Smeaton, James Brindley, William Fairbairn,
Russian Imperial Guard, Guards Corps (German Empire), Battle of Gravelotte, Secret Service Bureau (-> MI6), Vernon Kell,
Okhrana, Safari, Uganda Railway, Smithsonian-Roosevelt African expedition, Rifle grenade, Congreve rocket, Steam shovel,
Culebra Cut, Opera, Rinaldo (opera), Maxim gun, Battle of Omdurman, Royal Marines, Spanish Marine Infantry, Netherlands
Marine Corps.

| unit | was | now (source) |
|---|---|---|
| Petardiers | Cahors, May 1580, Henry of Navarre (no page has it: Siege_of_Cahors is 404, Cahors has nothing); "opened in moments a gate that guns needed days for" | Cahors dropped; invented in France in 1579, brass or iron, bell- or box-shaped, 2-3 kg, slow match, madrier, hooks and rings (Petard); Hamlet 3.4 and the sense of "enginer" (Hoist with his own petard); the WWII petard mortar |
| Sea Soldiers | "Korps Mariniers raised 10 December 1665"; "musket, bayonet and cutlass", "fighting tops" | the Regiment de Marine of De Witt and De Ruyter, 10 December 1665, prominent at the Medway 10-14 June 1667 (Netherlands Marine Corps); Charles V assigned the Old Sea Companies of Naples to the galley squadrons in 1537, oldest marine unit (Spanish Marine Infantry); 28 October 1664, 1,200 men of the London trained bands (Royal Marines); arms reduced to musket and sword |
| Naval Brigade | Sevastopol batteries "through the winter"; Shannon "up the Ganges"; Peking legations | Peel at Sevastopol 18 October 1854 throwing the shell (William Peel); Shannon's brigade at Lucknow, Peel wounded; one ship action 1850-1914, gunnery school at Portsmouth; Terrible and Powerful's guns hauled for Ladysmith in October 1899, the Boxer Rebellion 1900, the field gun competition (Naval brigade) |
| Veterinary Surgeons | "In 1761" (pages disagree: 1761 / 1762 / 1764); Vienna, Turin, Copenhagen, Berlin; graduates "soon with the cavalry" | "in the early 1760s"; Alfort 1765 (Claude Bourgelat); London 1791, Granville Penn, a Lyon principal, John Shipp the first qualified army veterinary surgeon 1796 (Royal Veterinary College); the list of later schools dropped |
| Millwrights | overshot "about twice as well" (helper: not on the page) | the 1759 paper, Copley Medal, seven years of model tests, the overshot / undershot explanation without the figure (John Smeaton); Brindley apprenticed at 17, Derbyshire, the canal of 1761 for the duke's coal; Fairbairn an apprentice millwright at Newcastle |
| Palace Guard | officers "from the leading families"; Guard "an army corps" | an elite corps of all arms stationed around Saint Petersburg, disbanded 1917 (Russian Imperial Guard); Berlin, Potsdam and nearby towns, Koniggratz, disbanded after the First World War (Guards Corps); Saint-Privat 18 August 1870, the largest battle of the war (Battle of Gravelotte) |
| Secret Service Agents | Okhrana agency "in Paris from 1883"; "October 1909" vs 4 July (helper: conflict); "fear of German espionage"; Kell / Cumming split | Foreign Agency, Rachkovsky in Paris 1884-1902 (Okhrana); founded 1 October 1909 by the War Office and the Admiralty with Kell and Cumming, split into MI5 and MI6 (Vernon Kell, MI6); green-ink C, the chief still called C. The 4 July date of the helper's infobox is not used |
| Bootleggers | (all dates from memory) | unit dropped |
| Safari Outfit | Uganda Railway "reached Nairobi in 1899"; motor cars in the 1920s; national parks after 1945 | dropped; Swahili / Arabic word (Safari); porters, gun-bearers, tent men, guides, askari; outfitters and the clothing; Roosevelt landed at Mombasa in April 1909, back June 1910, about 11,400 animal specimens, eight years to catalogue (Smithsonian-Roosevelt African expedition) |
| Rifle Grenadiers | V-B "of 1916" (helper: page 404); "sat in a cup" | Hale's rod grenade patented 1908, blank cartridge, eighteenth-century cup dischargers, wide use in the First World War, the V-B fired by an ordinary cartridge whose bullet passes through and strikes a plate, about 200 yards (Rifle grenade); the year 1916 dropped |
| Rocket Troop | "rockets came to Britain from India" (Congreve denied copying them); "rifled artillery left them behind" | Mysore rockets sent home after 1799; Congreve from 1804 at Woolwich; Copenhagen 1807, ~300 rockets with >14,000 missiles; one horse artilleryman in three carried a trough; Rocket Brigade 7 June 1813, Leipzig 18 October 1813 at Paunsdorf, Bogue killed, horses bolting; 2nd Rocket Troop RHA 1 January 1814 (Congreve rocket) |
| Steam Shovel Crew | "a craneman to work the dipper"; "about a hundred great steam shovels dug the Culebra Cut"; spoil trains "day and night" | crew of at least three, engineer, fireman, ground man; 102 shovels at Panama; crews racing (Steam shovel); spoil trains almost every minute at the busiest times (Culebra Cut); Bingham Canyon first of the open-pit mines |
| Opera Company | "impresarios", castrati "best-paid", touring to Russia and the Americas, Rinaldo "began three decades of seasons" | Peri's Euridice 1600, Orfeo at Mantua 1607, the ticketed carnival season of 1637, castrati and Farinelli, Senesino, Bordoni, Italian opera ruling every stage but the French (Opera); Rinaldo 1711 the first Italian opera written for London, an all-Italian company (Rinaldo) |
| Maxim Gun Section | "sections of two guns"; "a cloth belt" | crew roles as the page gives them; Hatton Garden; 600 rounds = 60 riflemen; Wissmann's East African expedition the first unit to receive it, 1888 (Maxim gun); Omdurman 2 September 1898 (Battle of Omdurman; the 12,000 / 47 figures confirmed by the author's check) |

No quotations in the batch. The Help texts call their units Industrial (Secret Service Agents x88, round 8 Industrial)
and nothing else names an era.

## 5. Text rules, engine sense, art

- ASCII, no percent / markup, pedias 135-160 words; museum-label tone for the machine gun, rockets and petard (no how-to).
- Engine sense: `diff_uc.txt` re-generated; the differences are the author's justified list (notes 2) plus the Rocket
  Troop's new `PrereqTech`. The Opera Company carries the Entertainer's Action unchanged: Entertain gives culture and
  shortens anarchy, the unit is used up in 80 of 100 cases and gains the Experienced Artist promotion otherwise - the Help
  now says so (it described only the gain).
- Art: 13 one-line briefs; the Bootleggers' row is gone with the unit.

## 6. Open

1. Re-run after `TECH_PLAN_R11.final` (section 1).
2. Bench: the three pack-unit merge entries of section 3 (the Kuba Mask Dancers' Actions in particular).
3. For the coordinator: the Maxim Gun Section stands one column after the live Gatling Gun and outvalues it per hammer
   (kept; the alternative is a later live technology at x86-89, e.g. Artillery x87, which keeps the window at 10).
4. The plan row UC08 (Bootleggers) stays in `UNITS_PLAN_R11.tsv`; `verify_uc.py` knows it as DROPPED.
