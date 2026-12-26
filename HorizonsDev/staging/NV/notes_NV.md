# Batch NV - role promotion lines (round 8 "Crescendo", guide section 7, bullet NV)

Author: r8-nv, 2026-11-14. Nine promotion lines of four ranks (36 promotions, 9 lines) for the civilian and support
roles the mod's 334 lines serve worst. Everything is written by `_work\gen_nv.py` from ONE table (`LINES`).

## Files

| file | what |
|---|---|
| `Modules\Horizons\Horizons_NV_CIV4PromotionLineInfos.xml` | 9 `PROMOTIONLINE_HZ_*` (root `Civ4PromotionLineInfos`, header as the TB module) |
| `Modules\Horizons\Horizons_NV_CIV4PromotionInfos.xml` | 36 `PROMOTION_HZ_<LINE>1..4` |
| `XML\GameText\Modules\Horizons\Horizons_NV_CIV4GameText.xml` | 81 texts: 9 line names, 36 rank names, 36 one-paragraph `_PEDIA` texts |
| `art_NV.tsv` | 36 `promo` rows (`hz_promo_<line><n>`; one emblem per line, rank shown as 1-4 gold pips) |
| `promos_NV.tsv` | the made-things table (promotion, name, line, rank, technology, who qualifies, effect in words) |
| `_work\gen_nv.py` | generator (the table) |
| `_work\verify_nv.py` | my checker (rules below) |
| `_work\reach_nv.py`, `_work\linedump_nv.py` | read-only analysis: earnable promotions per role; dump of a live line / a unit's promotions |

## How the roles were ranked (reach_nv.py; live core + MLF modules, comments stripped, dead techs and status / equipment / leader promotions excluded, game-option promotions counted apart)

"Own" = promotions qualified through the role's MAIN unit combat (the role-specific ones); "all" = every promotion the
role's units can earn through any of their sub-combats (mostly generic combat lines). Medians over the role's live units.

| role (main combat) | units | own before | all before | NV line | own after |
|---|---|---|---|---|---|
| missionaries (MISSIONARY) | 30 | **0** | 9 | Itinerancy | 4 |
| work boats (SEA_WORKER) | 8 | **0** | 9 | Watermen | 4 |
| traders, land and sea (TRADE) | 14 + 5 | 8 | 28 / 88 | Caravaneer | 12 |
| healers (HEALTH_CARE) | 20 | 16 | 62 | Triage | 20 |
| land workers (WORKER) | 17 | 16 | 25 | Groundwork | 20 |
| entertainers + troupes (ENTERTAINER) | 15 | 29 | 38 | Strolling Players | 33 |
| hunters (HUNTER) | 8 | 42 | 111 | Fieldcraft | 46 |
| police (LAW_ENFORCEMENT) | 17 | 60 | 178 | Constabulary | 64 |
| explorers land / sea (RECON / EXPLORER sub-combat) | 11 / 6 | 65 / 62 | 131 / 139 | Wayfinding | 69 / 66 |

(Settlers 0 and administrators 0 are also unserved but outside the brief.) The brief's roles each got one line; the
two zero-count roles (missionaries, work boats) and the near-zero traders come first. If the coordinator wants fewer
than 36, cut Wayfinding and Constabulary first - explorers and police are the best-served roles.

## What was made

| line | qualifies (line `UnitCombatPrereqTypes` minus `NotOnUnitCombatTypes`) | I | II | III | IV |
|---|---|---|---|---|---|
| Itinerancy | MISSIONARY (30 units incl. the Inquisitor); not sea/air | Scriptures: +1 move | Pilgrimage: double move in forest, ancient forest, jungle | Printing Press: +25 capture resistance, -20 upkeep | Steam Power: +1 move |
| Groundwork | WORKER, COMBAT_WORKER (17 units) | Road Building: +20 work on marsh, muddy; +20 in swamp | Canal Locks: +20 on marsh, muddy, rocky, badland | Railroad: +20 on rocky, badland, jagged, barren, scrub; +20 in swamp | Civil Engineering: +1 move; +20 on jagged, barren, scrub, marsh, muddy |
| Watermen | SEA_WORKER (8 units) | Fishing: +1 move | Seafaring: +25 work on coasts and lakes | Commercial Whaling: -20 upkeep; +25 work on deep coast, seas, oceans | Oceanography: +1 move; +25 on coasts and lakes |
| Caravaneer | TRADE minus the five spaceship combats (15 units; the 4 space freighters stay with NS) | Caravan Trade: double move on desert, dunes, salt flats; +10 capture resistance | Insurance: +15 capture resistance, -10 upkeep | Banking: -20 upkeep | Containerization: +1 move |
| Triage | HEALTH_CARE (23 units incl. Hospital Ship II) | Ancient Medicine: +1 unit healed | Battlefield Medicine: +1 move | Germ Theory: +5 heal on its plot; disease -1 per turn in its city | Vertical Flight: +1 unit healed; +5 heal on adjacent plots |
| Strolling Players | ENTERTAINER minus spaceship combats (14 units; Zero-G Acrobats excluded) | Drama: +1 move | Opera: -20 upkeep, +20 capture resistance | Railroad: +1 happiness in the city it stands in | Radio: +1 happiness, +1 move |
| Fieldcraft | HUNTER (9 units incl. Park Ranger) | Tracking: +10 heal in neutral, +5 in enemy land | Archery: +15 withdrawal | Wildlife Conservation: +25 experience | Conservation Biology: heals after moving; +1 visibility |
| Constabulary | LAW_ENFORCEMENT (23 units incl. guard / police dogs, Shaolin monk, Inquisitor) | Law Enforcement: crime -1 and flammability -1 per turn in its city | Warrants and Decrees: +5 investigation | Deputization: +10 revolt protection, +10 capture chance | Radio: +1 move |
| Wayfinding | EXPLORER sub-combat minus HUNTER (18 units, land and sea; also Scout Mech and the hero Lara Croft) | Exploration: +1 visibility | Cartography: +10 heal in neutral land | Navigation: +1 move | Satellite Navigation: +1 visibility |

Every rank: `Sound AS2D_IF_LEVELUP`, `Help` = the `_PEDIA` text, `PromotionPrereq` = previous rank, `AIWeightbyUnitCombatTypes`
+20 for the line's combats, button `Art/Interface/Buttons/Horizons/hz_promo_<line><n>.dds`. No `OnGameOptions` (role lines
for every game). Technologies are all live and enabled and climb the grid inside each line (verify rule 1). Brigantine
(EXPLORE_SEA by AI but NAVAL_COMBATANT, no EXPLORER sub-combat) gets no Wayfinding - it is a warship.

## Engine facts used (READ in `HZ\engine\c2c\Sources`)

* Experience of civilians: healers +0.1 XP per unit healed (`CvUnit.cpp` 7416, 7528); workers XP on finishing a build
  = build time / (work rate / 50) hundredths (11243); police +0.05 per investigation turn (`CvCity.cpp` 23836); traders
  +0.1 per trade mission when they survive it (`CvUnit.cpp` 10391); missionaries are killed by spreading (`CvUnit::spread`
  9699ff, kill at +65) and so only get experience at creation; work boats: most sea builds are `bKill` (fishing / whaling
  boats, kelp, offshore platform ...) but lighthouses, beacons, kelp harvest, sea mill, tidal harness, marine preserve,
  sanitize water are not, and give XP.
* Experience at creation (`CvCity::getProductionExperience` 3211, `addProductionExperience` 3277): city / player free XP and
  state-religion XP for every unit; the specialist, unit-combat and DOMAIN free XP only if `CvUnitInfo::canAcquireExperience`
  (`CvUnitInfo.cpp` 1142) - which is true only if some promotion lists the unit's MAIN combat in its OWN `<UnitCombats>`
  (`CvPromotionInfo::getUnitCombat` = `m_pbUnitCombat`, `CvInfos.cpp` 2582, 4808; a line's `UnitCombatPrereqTypes` do not
  count). Today that is false for MISSIONARY, SEA_WORKER and ENTERTAINER. **Rank I of every NV line therefore lists the
  line's combats in its own `UnitCombats`**, which switches it on: missionaries, work boats, entertainers and the pack's
  troupes will now receive the city's land / sea / unit-combat free experience when built, so a city with barracks-type
  buildings turns them out able to take a rank or two at once. (Coordinator decision 1 below.)
* Levels: XP needed for the next level = (level^2 + 1) + 0.99, floored: 2, 5, 10, 17 for ranks I-IV
  (`calcBaseExpNeeded`, `CvGameCoreUtils.cpp` 4303).
* AI choice (`CvUnitAI::AI_promote` 840: best `AI_promotionValue` if > 0). `CvPlayerAI::AI_promotionValue` runs from 27146 to
  **31724** (the facts file says 29621). Terms used here, with the UnitAIs they reward: moves 28678 (all; x40 explore /
  healer, x25 others), visibility 28659 (explore, see-invisible, pirate), withdrawal 28853 (all), upkeep 28947 (all; value
  minus modifier, so a cut scores), capture resistance 30674 / probability 30657 (all), investigation 28594 (property
  control, investigator), celebrity 27673 (city defence, healer, property control), experience percent 30747 (all),
  heal support / same tile / adjacent 28206 / 28243 / 28285 (all, most for healers), neutral / enemy heal 28051 / 28003
  (all, x3 for hunters and explorers), always heal 28443, terrain / feature double move 30915 / 31027 (by the share of such
  tiles in the unit's area), TerrainWorks / FeatureWorks 30923 / 31159 (WORKER by share of tiles, every other UnitAI +1),
  PropertyManipulators 27783 (property control x10 x AIWeight, healer / city defence / investigator /10).
  verify_nv.py rule 3 checks every rank against this table for every UnitAI of its role.
* **Two corrections to ENGINE_FACTS_R8_UNITS 5.4:** (a) `PropertyManipulators` ARE valued (27783-27843, constant sources
  only); (b) at 31711-31713 any promotion the unit can acquire is floored at value 1 before the random 0-24 is added, so even
  an exotic-only promotion is chosen when nothing better is on offer - the brief's rule (a known effect on every rank) is
  still kept here.
* `iWorkRateModifier` (all builds) is NOT valued by the AI (no reference in CvPlayerAI); `BuildWorkRateModifierChangeTypes`
  is valued (30785) and read (`CvInfos.cpp` 5054, applied `CvUnit.cpp` 20838, used in `workRate` 34864) but has no live use,
  so the validator's tag-path rule rejects it - the workers' lines use `TerrainWorks` / `FeatureWorks` on the terrains no
  live worker line covers (field: grassland / plains / lush; desert: desert / dunes / salt flats; polar: taiga / tundra /
  permafrost; hill: hills / peaks; forest: forest / bamboo / jungle). Groundwork takes marsh, muddy, swamp, rocky, badland,
  jagged, barren, scrub.
* Promotion texts: `PromotionInfo` has no `Civilopedia` tag (schema `C2C_CIV4UnitSchema.xml` 2305ff); the pedia page and
  the hover both print `<Help>` (`CvGameTextMgr.cpp` 15073-15077 via `setPromotionHelp`, `PediaPromotion.py` 145). So the
  guide's `_PEDIA` paragraph is attached as `<Help>`; paragraphs are kept to 300-550 characters because they also show in
  the promotion hover.
* Celebrity happiness: the city adds the positive `iCelebrityHappy` of every unit on its plot (`CvCity.cpp` 5691, 5814).
* Upkeep modifier: percent on base upkeep (`CvUnit::calcUpkeep100` 17234); the role units carry 1-16 upkeep each.

## Checks (last runs)

* `python HZ\tools\hz_validate.py HZ\staging\NV` -> `ERRORS: 36   WARNINGS: 10`. All 36 errors are
  `unknown identifier PROMOTIONLINE_HZ_<X> in <PromotionLine>` and the warnings are "Horizons_NV_CIV4PromotionLineInfos.xml
  does not match any known kind" plus the 9 line-name texts "not referenced" (because the tool does not read line files):
  the tool does not know the PromotionLineInfo kind yet (facts file 3.1 / 11.2). Nothing else is reported: tag paths,
  technologies, terrains, features, unit combats, properties, text keys and the GameText XSD all pass.
* `python _work\verify_nv.py` -> `verify_nv: 0 errors, 8 warnings`. Accepted warnings: Strolling Players III scores only
  its flat AIWeight for troupes (UNITAI_MERCHANT does not value celebrity; entertainers do); Constabulary II scores only
  the AIWeight for the three Imperial Guards (CITY_DEFENSE does not value investigation); Zero-G Acrobats and the four
  space freighters get no NV line (spaceship combats excluded on purpose: space hulls are batch NS's); Brigantine (above).

## Coordinator decisions (answered 2026-11-14: 1 and 2 accepted, no cuts; the workers' line renamed Navvies -> Groundwork because batch MB has the unit UNIT_HZ_NAVVIES "Navvies"; names_r8.py: free)

1. Rank I `UnitCombats` switch `canAcquireExperience` on for missionaries, work boats, entertainers and troupes (they
   will get the city's domain / unit-combat XP when built). Remove the `UnitCombats` block in `promo_xml()` to undo.
2. The `_PEDIA` text rides on `<Help>` (only route to the pedia); NS / NT face the same choice.
3. If fewer promotions are wanted, drop Wayfinding, then Constabulary (best-served roles).

## Tests needed in the game

1. The line file loads from the module (the TB module proves module line files load); the 9 lines show in the pedia.
2. A missionary built in a city with land free XP arrives with experience and can take Itinerancy I; AI missionaries take it.
3. A worker on marsh with Groundwork works faster (hover shows the work modifier); TerrainWorks on a work boat on coast.
4. A healer with Triage III lowers disease in its city; Constabulary I lowers crime and flammability.
5. Hover / pedia show the effects plus the paragraph without clipping.

## Sources of the texts (checked 2026-11-14)

* Itinerancy I - Edicts of Ashoka / Major Rock Edicts (Rock Edict 13 names Antiochus, Ptolemy, Antigonus, Magas,
  Alexander): https://en.wikipedia.org/wiki/Major_Rock_Edicts ; Mahinda, Ashoka's son by Sri Lankan tradition, converted
  Devanampiya Tissa: https://en.wikipedia.org/wiki/Mahinda_(Buddhist_monk)
* Itinerancy II - Columba crossed to Iona c. 563 with twelve companions: https://en.wikipedia.org/wiki/Columba ; Aidan,
  monk of Iona, bishop of Lindisfarne 635, Bede: on foot, never on horseback unless compelled, talking with people on the
  way (paraphrase of Bede, Ecclesiastical History): https://en.wikipedia.org/wiki/Aidan_of_Lindisfarne
* Itinerancy III - Ricci reached Beijing 1598, invited to court 1601, adopted literati dress, world map 1602:
  https://en.wikipedia.org/wiki/Matteo_Ricci
* Itinerancy IV - Vivekananda left Bombay 31 May 1893 via Japan, China, Canada; Chicago address 11 Sept 1893; Ramakrishna
  Mission 1 May 1897: https://en.wikipedia.org/wiki/Swami_Vivekananda
* Groundwork I - Appian Way begun 312 BC by Appius Claudius Caecus, Pontine Marshes, canal alongside (162 BC):
  https://en.wikipedia.org/wiki/Appian_Way ; Horace, Satires 1.5 (night on the canal boat, frogs, mosquitoes, singing
  boatmen): https://cts.perseids.org/read/latinLit/phi0893/phi004/perseus-eng2/1.5.1-1.5.86 and
  https://www.wikipedia.org/wiki/Satires_(Horace) (journey dated 37 or 36 BC - no year given in the text)
* Groundwork II - navvy from navigator, canal age: https://en.wikipedia.org/wiki/Navvy ; Bridgewater Canal, Gilbert and the
  duke's plan, Brindley engineer, first boat over Barton Aqueduct 17 July 1761: https://en.wikipedia.org/wiki/Bridgewater_Canal
* Groundwork III - 250,000 navvies at the apex of railway building: https://en.wikipedia.org/wiki/Navvy ; Chat Moss floated on
  bound heather and branches, tar, rubble; first train 1830: https://en.wikipedia.org/wiki/Chat_Moss
* Groundwork IV - Culebra Cut slides, 76 million m3 dug of which about 23 million slid in, shovels met 20 May 1913, canal
  opened 1914: https://en.wikipedia.org/wiki/Culebra_Cut
* Watermen I - Sakitari Cave shell fishhooks c. 23,000 years (PNAS 2016, Fujita et al.):
  https://www.smithsonianmag.com/smart-news/worlds-oldest-fish-hooks-discovered-okinawa-180960529/ and
  https://csmonitor.com/Science/2016/0919/World-s-oldest-fish-hooks-What-they-tell-us-about-Paleolithic-Japan
* Watermen II - Pharos built 284-246 BC under Ptolemy II, Sostratus of Cnidus named by Strabo / Pliny, about 100 m+:
  https://en.wikipedia.org/wiki/Lighthouse_of_Alexandria
* Watermen III - Red Bay, Basque whaling 16th century, right and bowhead whales, San Juan lost 1565 near Saddle Island,
  World Heritage 2013: https://en.wikipedia.org/wiki/Red_Bay_Basque_Whaling_Station
* Watermen IV - Challenger: left Portsmouth 21 Dec 1872, back 24 May 1876, 68,890 nautical miles, 8,184 m sounding on
  23 March 1875, about 4,000-4,700 new species: https://en.wikipedia.org/wiki/Challenger_expedition
* Caravaneer I - Nabataean incense trade through Petra to Gaza, annexed by Rome AD 106 under Trajan:
  https://en.wikipedia.org/wiki/Nabataean_Kingdom
* Caravaneer II - Genoese insurance contracts of 1343 and 1347 (written "by the 1340s" because the record moved):
  https://iris.unige.it/retrieve/e268c4ce-017b-a6b7-e053-3a05fe0adea1/Piccinno_Iodice.pdf and
  https://conversableeconomist.com/2024/06/25/the-birth-of-insurance-markets-14th-century-italian-maritime-trading/
* Caravaneer III - Medici bank 1397, Giovanni di Bicci, bills of exchange, branches Bruges, London, Venice, Avignon:
  https://en.wikipedia.org/wiki/Medici_Bank
* Caravaneer IV - Ideal X 26 April 1956, Newark to Houston, 58 containers, McLean's Pan-Atlantic Steamship Company:
  https://en.wikipedia.org/wiki/SS_Ideal_X
* Triage I - Inchtuthil built AD 82 or 83, evacuated 86/87, valetudinarium of 5,000 m2: https://en.wikipedia.org/wiki/Inchtuthil
* Triage II - Larrey, Army of the Rhine 1792, flying ambulances, triage regardless of rank or nationality:
  https://en.wikipedia.org/wiki/Dominique_Jean_Larrey
* Triage III - Nightingale at Scutari early November 1854, Sanitary Commission March 1855 (sewers, ventilation), death
  rate fell, disease deaths far above wound deaths, statistics and polar diagrams: https://en.wikipedia.org/wiki/Florence_Nightingale
* Triage IV - Carter Harman, 1st Air Commando Group, YR-4B, Burma, April 1944 (exact day disputed, so only the month is
  given), first combat helicopter rescue: https://www.defensemedianetwork.com/stories/first-helicopter-rescue/ and
  https://sikorskyarchives.com/first-military-combat-rescue/
* Strolling Players I - Artists of Dionysus attested from the 270s BC, hired by cities and kings, Delphic grant of
  asylia c. 279/278 BC: https://en.wikipedia.org/wiki/Artists_of_Dionysus
* Strolling Players II - I Gelosi 1569-1604, first troupe with noble patronage, 1577 trip to France at Henry III's
  request, captured by Huguenots, ransom paid by the king: https://en.wikipedia.org/wiki/I_Gelosi
* Strolling Players III - Jenny Lind, 1850 to America, 93 concerts under Barnum, about 350,000 dollars, gave to charity,
  mainly free schools in Sweden: https://en.wikipedia.org/wiki/Jenny_Lind
* Strolling Players IV - WSM Barn Dance 28 Nov 1925 with Uncle Jimmy Thompson, George D. Hay; 50,000 watts, nearly 30
  states in the 1930s: https://en.wikipedia.org/wiki/Grand_Ole_Opry
* Fieldcraft I - Schoningen spears, excavated 1994-1999, lakeshore, butchered horses, datings from about 300,000 (TL) to
  about 200,000 years (2025 study): https://en.wikipedia.org/wiki/Sch%C3%B6ningen_spears
* Fieldcraft II - Sibudu stone points c. 64,000 years, impact damage and resin glue (Lombard and Phillipson, Antiquity 84,
  2010): https://www.cambridge.org/core/journals/antiquity/article/abs/indications-of-bow-and-stonetipped-arrow-use-64-000-years-ago-in-kwazulunatal-south-africa/89AF638BE5E64CEAC63363EFDD4D5E8F
* Fieldcraft III - Yellowstone 1 March 1872, Army 1886-1916 against poaching, Park Protection Act 7 May 1894:
  https://en.wikipedia.org/wiki/Yellowstone_National_Park
* Fieldcraft IV - Frank and John Craighead (both dead: 2001, 2016) radio-collared Yellowstone grizzlies 1961/62, study
  1959-71, threatened listing: https://www.nationalgeographic.com/science/article/john-craighead-yellowstone-bears-biologist
  and https://wyofile.com/?p=384
* Constabulary I - vigiles AD 6, seven cohorts, slave-sale tax, fires, night watch, thieves: https://en.wikipedia.org/wiki/Vigiles
* Constabulary II - Bow Street Runners 1749, Henry Fielding, six men, John Fielding, disbanded 1839:
  https://en.wikipedia.org/wiki/Bow_Street_Runners
* Constabulary III - Metropolitan Police Act (royal assent 19 June 1829), Peel Home Secretary, first constables on the
  streets 29 Sept 1829, joint commissioners Rowan and Mayne: https://en.wikipedia.org/wiki/Metropolitan_Police_Act_1829 and
  https://en.wikipedia.org/wiki/Metropolitan_Police
* Constabulary IV - Detroit one-way radio dispatch 7 April 1928, Kenneth Cox and Robert Batts, faster response and more
  arrests: https://ethw.org/Milestones:One-Way_Police_Radio_Communication%2C_1928
* Wayfinding I - Pytheas c. 325 BC, Britain, Thule six days north, midnight sun, polar ice, moon and tides:
  https://en.wikipedia.org/wiki/Pytheas
* Wayfinding II - Ibn Battuta left Tangier June 1325, 24 years, about 117,000 km, fityan hospices in more than 25
  Anatolian towns: https://en.wikipedia.org/wiki/Ibn_Battuta
* Wayfinding III - Magellan fleet left 20 Sept 1519, five ships, about 270 men; Victoria under Elcano at Sanlucar
  6 Sept 1522 with 18 men: https://en.wikipedia.org/wiki/Magellan_expedition
* Wayfinding IV - first Block I GPS satellite 1978, full operational capability April 1995 (Air Force Space Command):
  https://en.wikipedia.org/wiki/Global_Positioning_System

No quotations are used (Bede and Horace are paraphrased and attributed). No living persons.
