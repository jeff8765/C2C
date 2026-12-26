# Batch RH - round 11 "Grandeur", thread "the Saddle" (horse peoples, herding, what replaced the horse)

Author: r11-rh, 2026-11-28. Generator `_work\gen_rh.py` (ONE table; never hand-edit the XML), checker
`_work\verify_rh.py`, fact check `_work\factcheck_RH.md`. Scout page `content\r11\scout\saddle.md`.

**Reviewed 2026-11-28 by r11-rev-t1 on the FINAL plan - read `_work\review_RH.md` first; where this file disagrees
with it, the review holds** (no food on any building any more; capstone trimmed to the capstone rule; all seven
quotations read verbatim; Legged Robots is Transhuman, Riding Academies x73 before Veterinary Schools x76).

## 1. The list (written first; names passed through `tools\names_r11.py --mine RH`: all free)

Technologies (draft rows, `priority` = must; Types and names fixed by the draft):

| tech | era | content |
|---|---|---|
| TECH_HZ_PASTORAL_NOMADISM (Pastoral Nomadism) | Ancient (plan x34, cc 31) | Felt Makers' Yard; WW Arzhan Kurgan |
| TECH_HZ_CAMEL_SADDLES (Camel Saddles) | Ancient (plan x34, cc 31) | Camel Saddler; WW Great Colonnade of Palmyra |
| TECH_HZ_RIDING_ACADEMIES (Riding Academies) | Renaissance (provisional) | Riding Academy; WW Winter Riding School |
| TECH_HZ_VETERINARY_SCHOOLS (Veterinary Schools) | Renaissance (provisional) | Veterinary College; capstone NW Royal Veterinary School of Lyon |
| TECH_HZ_RANCHING (Ranching) | Industrial (provisional) | Estancia; WW Union Stock Yards; unit Cattle Drive Outfit |
| TECH_HZ_LIVESTOCK_GENOMICS (Livestock Genomics) | Information (plan x128, cc 92) | Genomic Breeding Centre |
| TECH_HZ_LEGGED_ROBOTS (Legged Robots) | Nanotech (provisional) | Gait Laboratory; space Hull Walker Bay (orbital); space Regolith Hauler Depot (Moon / Mars); units Robot Mule, Lava-Tube Walker |

Items:

| Type | name | kind | tech | gates | effect (one line) |
|---|---|---|---|---|---|
| BUILDING_HZ_FELT_MAKERS_YARD | Felt Makers' Yard | REG Earth | Pastoral Nomadism | Wool or Sheep | production, culture, health |
| BUILDING_HZ_ARZHAN_KURGAN | Arzhan Kurgan | WW | Pastoral Nomadism | pop, Horse, Felt Makers' Yard | culture (doubling), Great General points, mounted experience |
| BUILDING_HZ_CAMEL_SADDLER | Camel Saddler | REG Earth | Camel Saddles | Camel | gold, a trade route, camel units built faster |
| BUILDING_HZ_GREAT_COLONNADE_OF_PALMYRA | Great Colonnade of Palmyra | WW | Camel Saddles | pop, Camel Saddler | trade routes, gold, culture, Great Merchant points |
| BUILDING_HZ_RIDING_ACADEMY | Riding Academy | REG Earth | Riding Academies | Horse; a stable | mounted experience, culture, education |
| BUILDING_HZ_WINTER_RIDING_SCHOOL | Winter Riding School | WW | Riding Academies | pop, Riding Academy | culture (doubling), happiness, tourism, every Riding Academy +culture |
| BUILDING_HZ_VETERINARY_COLLEGE | Veterinary College | REG Earth | Veterinary Schools | a veterinarian building | health, research, heals animals, disease down |
| BUILDING_HZ_CAPSTONE_SADDLE | Royal Veterinary School of Lyon | NW capstone | Veterinary Schools | 2 Riding Academies + 2 Veterinary Colleges | strengthens both everywhere; Tradition of the Saddle |
| BUILDING_HZ_ESTANCIA | Estancia | REG Earth | Ranching | Cow | food, gold |
| BUILDING_HZ_UNION_STOCK_YARDS | Union Stock Yards | WW | Ranching | pop, power?, Estancia | production, food, gold, every Estancia +gold |
| BUILDING_HZ_GENOMIC_BREEDING_CENTRE | Genomic Breeding Centre | REG Earth | Livestock Genomics | power; Cow, Sheep or Pig | food, research |
| BUILDING_HZ_GAIT_LABORATORY | Gait Laboratory | REG Earth | Legged Robots | power; Robotics Lab or Laboratory | production, research, engineer |
| BUILDING_HZ_HULL_WALKER_BAY | Hull Walker Bay | REG space (CISLUNAR + SOLAR_SYSTEM) | Legged Robots | a docking bay | production, lower maintenance |
| BUILDING_HZ_REGOLITH_HAULER_DEPOT | Regolith Hauler Depot | REG space (LUNAR + MARTIAN, decision 10) | Legged Robots | - | production, research |
| UNIT_HZ_CATTLE_DRIVE_OUTFIT | Cattle Drive Outfit | unit (trade / caravan) | Ranching | Cow; as the Mule Train | trade mission gold and hurry production, as a herd driven to market |
| UNIT_HZ_ROBOT_MULE | Robot Mule | unit (field support / healer) | Legged Robots | as the Ambulance (WWII) | heals the squad it walks with |
| UNIT_HZ_LAVA_TUBE_WALKER | Lava-Tube Walker | unit (space recon, Earth / Moon / Mars) | Legged Robots | launch site or docking bay | explorer of lunar and Martian ground |

Re-homes: none (no live content at column 25+ is a clean fit; see section 2).

The rest of this file (numbers, decisions, sources) follows below and is kept up to date by hand.

## 2. Numbers and decisions

- Prices: house rule (`content\r8\cost_levels_r8.tsv`, rule_REG / rule_NW / rule_WW) at the technology's `cost_col`,
  read from `TECH_PLAN_R11.tsv` at every run. On 2026-11-28 (~05:30) the plan held Pastoral Nomadism and Camel Saddles
  (x 34, cc 31), Riding Academies and Veterinary Schools (cc 60) and Livestock Genomics (x 128, cc 92). PROVISIONAL
  (era middle): **Ranching** (Industrial, cc 67) and **Legged Robots** (Nanotech, cc 105). Re-run `gen_rh.py` once
  the plan is complete: prices, unit costs and the "it leads to" sentences follow it.
- Quotas (ROUND11_GUIDE 4.1, T = 7): 9 ordinary buildings (T + 1 = 8; one on every technology), 2 of them space on
  the latest technology; 4 World Wonders (round(3.5) = 4, one per technology at most); 1 capstone; 3 units; 0
  re-homes; 2 of 7 technologies carry an effect (Camel Saddles `iTradeRoutes:1`, Veterinary Schools `iHealth:1`).
- Value check (`verify_rh.py`, `tools\wonder_rebalance.py` value()): Arzhan Kurgan 12.79 per 1,000 (Ancient median
  12.45), Great Colonnade of Palmyra 12.75 (12.45), Winter Riding School 6.17 (Renaissance 4.07), Union Stock Yards
  7.55 (Industrial 5.63); capstone 37.4 against 1.5 x 4.07 x 3.48 = 21.2. Mounted experience, unit production and
  healing are not in the value model, so the two Ancient wonders carry a little more culture and gold than they seem
  to need.
- Gates: continuous resource gates only on the live raw resources (BONUS_HORSE, BONUS_CAMEL, BONUS_COW, BONUS_SHEEP,
  BONUS_PIG, BONUS_WOOL) - all Prehistoric resources, revealed long before any RH technology. Construction-only gates
  name whole chains: Riding Academy needs a Stable, Knight's Stable or Modern Stable (the chain Stable -> Knight's
  Stable -> Modern Stable); Veterinary College an Ancient Veterinarian or Veterinarian (its replacement); Union Stock
  Yards an Estancia or a Meat Packing Plant; Gait Laboratory a Robotics Lab or Laboratory (replacement chains of
  these two not checked).
- No building obsoletes (none needs an XR retirement target); the capstone's prerequisites never obsolete.
- Space caps (ROUND9_GUIDE 5, by hand in `verify_rh.py`; the validator does not judge round-9 caps for round 11),
  both under the **Nanotech ordinary-building** cap (provisional era of Legged Robots; a later era only loosens it):
  - Hull Walker Bay (CISLUNAR + SOLAR_SYSTEM): production 6 of 10, commerce 0 of 40, no happiness / health, no
    percent modifier, iMaintenanceModifier -5 (allowed -5 / -10 / -15), HealUnitCombatTypes (mechanical +10, not a
    capped tag), no food, no per-citizen tag, ratings 1/1/1/1, iConquestProb 66, iHurryCostModifier 10000.
  - Regolith Hauler Depot (LUNAR + MARTIAN, the named worlds where it belongs - DECISIONS_R11 10; the validator notes
    R11-SPACE): production 8 of 10, commerce 4 of 40, nothing else; same shape. No building gate (as the live
    Regolith Robot Arena of the same two worlds).
- Units (each a deep copy of a live unit of the same role, `UNITS` section of the generator; every edit listed):
  - **Cattle Drive Outfit** = UNIT_HZ_MULE_TRAIN (MB, trade / caravan, Colonialism): PrereqTech Ranching, iCost =
    column median (650 at cc 67), BonusType BONUS_COW, iBaseTrade 85 -> 140 (a herd sold at a distant railhead),
    the hurry-production Constant = its own cost (as the Mule Train), own Capture, UnitUpgrades (Freight) and
    ObsoleteTech (Motorized Transportation) REMOVED so that it is never hidden or retired a column or two after it
    appears (decision 10 trap); art = the Gaucho Cavalry model (Cultures module), own button. MERCHANT AI: the AI
    does not train it (PRIMER 8.2) - a player's unit.
  - **Robot Mule** = UNIT_AMBULANCE_II (medic, Atomic): PrereqTech Legged Robots, iCost 4700 (cc 105), BonusType
    Service Bots, TrainCondition (automobiles, tyres, petroleum), cargo (iCargo, DomainCargo, SMNotSpecialCargo),
    the city disease PropertyManipulators and UnitUpgrades (Medevac Dropship) REMOVED; PrereqOrBuildings Gait
    Laboratory or Robotics Lab; iCombat 25 -> 60, iMoves 4 -> 3, iNumHealSupport 11 -> 6, heals people 20 / adjacent
    10 (no animals); sub-combats as the live Quadruped Scout (MD): unmanned, AI species, heals as tech (WHEELED and
    HEALS_ANIMALS dropped); art = the Quadruped Scout model at scale 0.6, own button.
  - **Lava-Tube Walker** = UNIT_LUNAR_ROVER (Pepper2000, recon, Earth + Moon): PrereqTech Legged Robots, iCost 4700,
    map categories EARTH + LUNAR + MARTIAN, iMaxPlayerInstances 1, the rover's Python Actions (explore the Moon) and
    bPillage / UNITAI_PILLAGE REMOVED, BonusType Automobiles -> Service Bots, iCombat 30 -> 60, iMoves 1 -> 2,
    iBaseUpkeep 11 -> 6, the same sub-combat swaps as the Robot Mule (no HEALS_ANIMALS there); art = Quadruped Scout
    model at 0.5, own button. Trained on Earth at a launch site, like the rover.
  - Upgrade edges: none in or out for all three, so the hiding rule (CvCity.cpp 2301) hides nothing and no live unit
    is touched; no role scan needed. None of the three is in `UNITS_PLAN_R11.tsv` (UB holds Ghulams, Hippiatroi,
    Horse Leeches, Border Reivers; UM holds the regiments; nothing herding, robotic or lunar). The scout's Camel Corps
    (the live Camel Trench Cavalry is the WWI camel corps), Cuirassier (live), Steppe Rider (live), Medical
    Veterinarian (live, and UB / UC's veterinary line) and Tractor (spare Farm Tractors, not placed) were left out.
- Re-homes: none. Candidates looked at and refused: Medical Veterinarian (TECH_MEDICINE) would cut into the
  UB / UC veterinary line; Ger, Riding School, Stable and the Herd buildings are at columns <= 24 (decision 3);
  Racing Stables and Meat Packing Plant have better homes where they are.

## 3. Doubts, other batches, coordinator

- **Validator state**: `ERRORS: 0  WARNINGS: 7` - all R11-K1 / "iCost not checked" for Ranching and Legged Robots,
  which the partial plan does not hold yet (DECISIONS 9). `USE_TRADITION = False` in `gen_rh.py` (DECISIONS 9: the
  reviewer turns it on once batch NA has staged PROMOTION_HZ_TRADITION_SADDLE); the capstone's Strategy already names
  the tradition.
- Capstone at Veterinary Schools, not Riding Academies: both are at cost column 60; the vet school is the thread's
  middle technology (4th of 7) and the first school of animal medicine is a clearer "institution" than another riding
  hall (the Winter Riding School is the WW).
- The Royal Veterinary School of Lyon continues today as VetAgro Sup; the item names the historical school, not the
  living institution. The Spanish Riding School (a living public company) is NOT the wonder's name - the wonder is
  the BUILDING, the Winter Riding School of 1729-35.
- Great Colonnade of Palmyra: the destruction of 2015 is stated in one plain sentence. PA (Near East wonders) does not
  hold Palmyra (searched its generator); if the reviewer prefers it in PA, the Camel Saddles WW slot can take PA's
  choice instead.
- Quotations: three stay unchecked (Herodotus, Xenophon, Roosevelt; gutenberg.org was down all day, Perseus gave
  only navigation) - `_work\factcheck_RH.md` lists them; the reviewer checks them or swaps in honest epigraphs.
- Robot Mule as a HEALER is an abstraction: the game models a squad's supplies (water, food, batteries, first-aid
  kits) as field healing, as the live Supply Train / Ambulance do; the Help text says so.
- Legged Robots carries both robots and both space buildings; if the plan puts it in the Information era the space
  buildings sit before the Nanotech caps table - then move them to the next thread technology (there is none later:
  keep them, the Information era has no space cities and they would wait for Nanotech docking bays anyway).
- For other batches: a promotion "Haute Ecole" (Riding Academies, +withdrawal for mounted units) and "Sure-Footed"
  (Legged Robots, hills / rough terrain movement) for NA / NB; a civic "Open Range" (Ranching, Economy) and
  "Pastoralism" (Pastoral Nomadism) for ID; a project "Rinderpest Eradication" (the second disease ever eradicated,
  declared 2011) for JB; an improvement "Summer Pasture" / "Cattle Ranch" (upgrade of Pasture) for WN; a story "The
  Great Drive" (move a Cattle Drive Outfit from an Estancia city to a city with a railway) for EA-EC.

## 4. Sources (one line per item; "memory" = from my own knowledge, checked in `_work\factcheck_RH.md`)

- TECH_HZ_PASTORAL_NOMADISM: D. W. Anthony, The Horse, the Wheel, and Language (Princeton, 2007) for wagons c. 3300
  BC and steppe riding; Arzhan 1 (Gryaznov 1980; Wikipedia "Arzhan (kurgan)"); Pazyryk (Rudenko, Frozen Tombs of
  Siberia, 1970); quote Herodotus IV.46, Godley (Loeb 1920) - VERIFY.
- TECH_HZ_CAMEL_SADDLES: R. W. Bulliet, The Camel and the Wheel (Harvard, 1975) for the North Arabian saddle (c.
  500-100 BC) and the end of wheeled transport; quote Qur'an 88:17, Pickthall (1930) (corpus.quran.com, checked).
- TECH_HZ_RIDING_ACADEMIES: Grisone, Gli ordini di cavalcare (Naples, 1550); Pluvinel, L'Instruction du Roy (1625;
  academy 1594); Spanish Riding School, first record 1565 (Wikipedia); La Gueriniere, Ecole de cavalerie (1733);
  quote Xenophon, On Horsemanship XI.6, Marchant (Loeb 1925) - VERIFY.
- TECH_HZ_VETERINARY_SCHOOLS: Lancisi, De bovilla peste (1715) for 1711; Bourgelat, Lyon 1761 / Alfort 1765 (fr.wikipedia
  "Ecole nationale veterinaire de Lyon"); Royal Veterinary College 1791; Koch 1876; Pasteur, Pouilly-le-Fort 1881;
  quote Pasteur, Lille, 7 December 1854 (Wikiquote, checked).
- TECH_HZ_RANCHING: cattle on Columbus's second voyage (1493); T. G. Jordan, North American Cattle-Ranching Frontiers
  (1993); Texas drives 1866 - mid-1880s; Glidden patent US 157,124 (1874); quote T. Roosevelt, Ranch Life and the
  Hunting-Trail (1888), ch. I - VERIFY.
- TECH_HZ_LIVESTOCK_GENOMICS: Meuwissen, Hayes and Goddard, Genetics 157 (2001) 1819-1829; Bovine Genome Sequencing
  and Analysis Consortium, Science 324 (2009) (L1 Dominette 01449); USDA genomic evaluations January 2009; FAO Global
  Plan of Action for Animal Genetic Resources (Interlaken, 2007); quote Darwin, Origin ch. I, p. 30 (Darwin Online; opening checked).
- TECH_HZ_LEGGED_ROBOTS: Muybridge 1878 (Wikipedia "The Horse in Motion"); GE walking truck (Mosher, 1965-69);
  Raibert, Legged Robots That Balance (MIT Press, 1986); BigDog 2005; LS3 2012-2015 (Wikipedia "Legged Squad Support
  System"); DARPA Subterranean Challenge 2018-2021; quote Shakespeare, Richard III V.4.
- BUILDING_HZ_FELT_MAKERS_YARD: Rudenko (1970) for the Pazyryk felts (swans, wall hangings, saddle covers); felt
  making by rolling (general ethnography). memory.
- BUILDING_HZ_ARZHAN_KURGAN: Gryaznov, Arzhan (1980); Wikipedia "Arzhan culture" (Tuva, c. 800 BC, Gryaznov 1970s,
  Arzhan 2 gold; checked); Chugunov, Parzinger and Nagler for Arzhan 2 (early 2000s).
- BUILDING_HZ_CAMEL_SADDLER: Bulliet (1975) for the shadad and the North African saddle. memory.
- BUILDING_HZ_GREAT_COLONNADE_OF_PALMYRA: Wikipedia "Great Colonnade at Palmyra" and "Palmyra" (Temple of Bel AD 32,
  Aurelian 272, UNESCO 1980, destruction 2015).
- BUILDING_HZ_RIDING_ACADEMY: Pluvinel's pillars; academies' curriculum (fencing, dancing, mathematics). memory.
- BUILDING_HZ_WINTER_RIDING_SCHOOL: Wikipedia "Spanish Riding School" (1729-35, J. E. Fischer von Erlach, Charles VI,
  checked); Lipica 1580, parliament 1848, dimensions 55 x 18 m and 46 columns from memory.
- BUILDING_HZ_VETERINARY_COLLEGE: general history of the early veterinary schools. memory.
- BUILDING_HZ_CAPSTONE_SADDLE: fr.wikipedia "Ecole nationale veterinaire de Lyon" (decree 4 August 1761, opening 1762
  in the logis de l'Abondance at La Guillotiere, royal title 1764, Alfort 1765; checked).
- BUILDING_HZ_ESTANCIA: Jordan (1993); saladeros of the Rio de la Plata. memory.
- BUILDING_HZ_UNION_STOCK_YARDS: Wikipedia "Union Stock Yards" (25 December 1865, nine railroads, 1924 peak, closed
  1971, gate, nine million animals a year by 1890; checked); Upton Sinclair, The Jungle (1906).
- BUILDING_HZ_GENOMIC_BREEDING_CENTRE: genomic selection practice (SNP chips, reference populations). memory.
- BUILDING_HZ_GAIT_LABORATORY: generic; force plates, motion capture, Raibert's hopping machines. memory.
- BUILDING_HZ_HULL_WALKER_BAY: extrapolation; NASA JPL LEMUR limbed robots (late 1990s / 2000s). memory.
- BUILDING_HZ_REGOLITH_HAULER_DEPOT: extrapolation; low-gravity legged robot tests (e.g. ETH Zurich SpaceBok, 2019).
  memory.
- UNIT_HZ_CATTLE_DRIVE_OUTFIT: J. M. Skaggs, The Cattle-Trailing Industry (1973); trail outfit composition, 10-15 miles
  a day, Abilene and Dodge City. memory.
- UNIT_HZ_ROBOT_MULE: Wikipedia "Legged Squad Support System" (payload, 2012, shelved 2015 for noise).
- UNIT_HZ_LAVA_TUBE_WALKER: Haruyama et al., Geophysical Research Letters 36 (2009) (Marius Hills pit, SELENE /
  Kaguya). memory.
- Great-person names: dates from memory (Wikipedia biographies); none of the ten is in `names_existing_r11.tsv` or another batch's gp_names (Robert Bakewell is TF's, replaced by William Youatt).
