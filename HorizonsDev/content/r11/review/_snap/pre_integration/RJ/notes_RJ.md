# Batch RJ - "the Jewel" (round 11 "Grandeur"): luxury crafts

REVIEW 2026-11-28 (r11-rev-t2, `_work\review_RJ.md`): plan FINAL, all 7 technologies placed. Capstone Green Vault
trimmed to 1.5 x OWN cost x Renaissance median = 7.1 (now 7.4; its prerequisites are ordinary buildings, so
capstone_plan.py's investment is the own cost - verify_rj changed), bForceNoPrereqScaling added, its Ivory / Amber /
Pearls happiness removed. Quotations verified: Suger as printed in Wikipedia "Renaissance of the 12th century"; Pliny
NH 37.75 (Bostock and Riley) at Perseus; Herodotus 1.50 (Sardis pedia: 117 half-bricks, four of refined gold, a lion
of refined gold) at Perseus. Texts corrected after the page-fetch reports 16 / 17 and today's reads: granulation (Sumer,
some five thousand years; Etruscans in the first millennium BC), Theophrastus' touchstone date removed, Gobelins' 1667
edict, its goldsmiths and Florentine inlayers and the mirror company's 1665 / Venetian workers removed, Fremy and Feil
1877 -> Fremy, Hannay 1879, ASEA's split-sphere press and GE's Project Superpressure removed, Skylab's indium antimonide
removed, Sardis' 1968 refinery and salt cementation -> the Lydian industrial quarter for parting electrum (the expedition
since 1958), Idar-Oberstein's grinders lying on benches removed (mills from the 18th century), Pala d'Oro "ordered from
Constantinople" -> "commissioned", Pietre Dure's Uffizi / Prague / Gobelins clauses removed. Every "it leads to" ending
removed.


Author `r11-rj`, 2026-11-28. Generator `_work\gen_rj.py` (ONE table), checker `_work\verify_rj.py`.

## 1. The list (written first)

Technologies (`must` rows of TECH_DRAFT_R11.tsv, batch RJ; T = 7; the spare Pearl Culture is not placed):

| tech | era | content |
|---|---|---|
| TECH_HZ_GOLDSMITHING Goldsmithing | Ancient | Goldsmiths' Workshop; WW Gold Refinery of Sardis |
| TECH_HZ_ENAMELLING Enamelling | Medieval | Enamellers' Workshop; WW Pala d'Oro (Venice) |
| TECH_HZ_GEM_CUTTING Gem Cutting | Medieval | Lapidary Mill; WW Peacock Throne (Agra / Delhi) |
| TECH_HZ_ROYAL_MANUFACTORIES Royal Manufactories | Renaissance | Pietre Dure Workshop; WW Gobelins Manufactory (Paris); capstone NW Green Vault (BUILDING_HZ_CAPSTONE_JEWEL, Dresden); re-home Malachite Lapidary Works |
| TECH_HZ_SYNTHETIC_GEMS Synthetic Gems | Industrial | Synthetic Ruby Works |
| TECH_HZ_DIAMOND_SYNTHESIS Diamond Synthesis | Atomic | Diamond Press Works |
| TECH_HZ_MICROGRAVITY_CRYSTAL_GROWTH Microgravity Crystal Growth | Nanotech | space: Orbital Crystal Furnace, Microgravity Gem Works |

Counts: 8 ordinary buildings (6 Earth + 2 orbital), 4 World Wonders, 1 capstone National Wonder, 0 units, 1 re-home.

One-line effects (the generator's `summary` cells are authoritative):
- Goldsmiths' Workshop: gold, a little culture, +1 happy with Gold Wares and with Silver Wares, a little crime.
- Gold Refinery of Sardis (WW): gold, free Gold Ingots and Silver Ingots, Great Merchant points; needs a Goldsmiths' Workshop.
- Enamellers' Workshop: culture, gold, +1 happy with Copper Wares and with Gold Wares, Great Artist points.
- Pala d'Oro (WW): culture (doubles), happiness, Great Artist points; needs an Enamellers' Workshop.
- Lapidary Mill: gold, +1 happy with Diamonds, Rubies and Sapphires, extra gold from gem resources.
- Peacock Throne (WW): happiness, gold, culture, Great Statesman points; needs a Lapidary Mill.
- Pietre Dure Workshop: culture, gold, a little production.
- Gobelins Manufactory (WW): culture (doubles), production, gold, Great Artist points, Great People rate; needs a Pietre Dure Workshop.
- Green Vault (capstone): strengthens every Goldsmiths' Workshop and Lapidary Mill; happiness, gold, culture; Tradition of the Jewel.
- Synthetic Ruby Works: production, gold, one free Gemstone.
- Diamond Press Works: production and a production percent, gold.
- Orbital Crystal Furnace (orbital): production, research, gold.
- Microgravity Gem Works (orbital): gold, culture, happiness.

Units: none (see section 3). Re-home: BUILDING_HZ_MALACHITE_LAPIDARY_WORKS (round 7 TR, Romanticism) -> Royal Manufactories
(its own text is about the imperial lapidary works of Peterhof and Yekaterinburg).

Names: every display name passed `tools\names_r11.py --mine RJ` (free); `--batch RJ`: 0 clashes. Rejected because taken
or too close: "Protein Crystal Laboratory" (round 9 BL, live), "Diamond Cutters' Workshop" (round 8's Diamond Cutting
Works, live), "Crown Jewels" (RC's capstone). Not used on purpose: Hall of Mirrors, Meissen, Sevres (porcelain and
mirror glass are the Kiln's), Kimberley (the Mine's), Skylab (live space content), any jewellery house that still
trades.

## Plan status

2026-11-28 (hand-back): `TECH_PLAN_R11.tsv` holds round-11 rows for 4 of the 7 RJ technologies (Goldsmithing x33
cost_col 31, Enamelling x58 cc49, Gem Cutting x59 cc49 - Medieval in the plan, not Renaissance as drafted -, Royal
Manufactories x76 cc60); `weave\plan_by_thread_r11.tsv` and `TECH_PLAN_R11.final` do not exist yet. **PROVISIONAL**
(gen_rj.py prints `PROVISIONAL:`; middle cost_col of the draft era): Synthetic Gems (Industrial, cc66), Diamond
Synthesis (Atomic, cc78), Microgravity Crystal Growth (Nanotech, cc104). The spare Pearl Culture is not placed. Re-run
`python _work\gen_rj.py` and `python _work\verify_rj.py` when the plan is complete; prices and the generated "leads
to" sentences follow. Pedia texts never name a neighbouring technology. A dropped technology: move its buildings to
the thread neighbour (`tech=`) and delete its `TECHS[...]` entry (gen_rj stops with "techs not matching" otherwise).

## 2. Decisions and numbers

- **Happiness and gold from the live luxuries, never as a gate.** The ordinary buildings use `BonusHappinessChanges`
  (166 live buildings) and the Lapidary Mill also `BonusCommercePercentChanges` (as the live Gemcutter / Jeweler):
  the building works without the resource and gives more with it, so no continuous gate can switch it off (PRIMER
  4.1). Resources named: Gold Wares, Silver Wares, Copper Wares, Diamond, Rubies, Sapphires, Lapis Lazuli (TR),
  Malachite (TR), Ivory, Amber, Pearls (capstone), free Gold Ingots / Silver Ingots (Sardis) and Gemstone (Synthetic
  Ruby Works). verify_rj.py checks that every one is live and tradeable (`TechCityTrade`) no later than the
  building's technology (all are tradeable by live column 31 or earlier).
- **Gates**: each World Wonder needs population and the thread building of its technology in the city (Sardis -
  Goldsmiths' Workshop, Pala d'Oro - Enamellers' Workshop, Peacock Throne - Lapidary Mill, Gobelins - Pietre Dure
  Workshop). Ordinary buildings have no gate except the Gem Works (needs the Crystal Furnace).
- **No obsolescence** on any RJ building (crafts and works stay; no XR fold needed).
- **Schema order**: the generator sorts every building's tags into the BuildingInfo sequence of
  `Assets\XML\Schema\C2C_CIV4BuildingsSchema.xml` (this batch uses tags RC did not); verify_rj checks it.
- **World Wonders** (verify_rj.py, `tools\wonder_rebalance.py` value(), per 1,000 hammers vs the core era median):
  Sardis 17.6 (Ancient 12.45), Pala d'Oro 7.15 (Medieval 6.71), Peacock Throne 9.0 (6.71), Gobelins 6.1
  (Renaissance 4.07).
- **Capstone** Green Vault (`BUILDING_HZ_CAPSTONE_JEWEL`) on Royal Manufactories (4th of 7; Augustus the Strong also
  founded Meissen): needs 2 Goldsmiths' Workshops + 2 Lapidary Mills (neither obsoletes; scale with map size),
  gives each +1 gold (`GlobalBuildingExtraCommerces`), +1 happy, +4 gold, +4 culture, +1 happy with Ivory / Amber /
  Pearls (its Ivory Room and Amber Cabinet). Value 23.8 against the capstone_plan target 14.2 (1.5 x investment 2,320
  x 4.07); trimmed from a first draft of 38.1 after the RP ruling (DECISIONS_R11 10). `FreePromoTypes
  PROMOTION_HZ_TRADITION_JEWEL` immediately before `MapCategoryTypes`; NA has staged it (+10 percent experience for
  aircraft; the validator knows it).
- **Technology effects**: one of seven - Goldsmithing `iHappiness:1` (whitelist, Ancient = first three eras).
  Flavours 3 per tech, no FLAVOR_MILITARY.
- The Synthetic Ruby Works' model value (18.6) is high only because the model prices `ExtraFreeBonuses` per city of
  the empire; the building itself gives 2 production, 3 gold, 2 research and one Gemstone.

### Space buildings (ROUND9_GUIDE 5 by hand; validate_r11 does not check round-9 space caps)

Both on Microgravity Crystal Growth (Nanotech, the thread's last technology); map categories exactly CISLUNAR +
SOLAR_SYSTEM; ratings 1/1/1/1, `iHurryCostModifier` 10000, `iConquestProb` 66, cost = rule_REG at the cost_col.

| building | cap (Nanotech ordinary) | used |
|---|---|---|
| Orbital Crystal Furnace | commerce <= 40 / production <= 10 / happy+health <= 4 / slots <= 2 / one percent <= 3 / no food / no per-citizen | commerce 16 (6 gold, 10 research), production 4, h+h 0, no percent, no food |
| Microgravity Gem Works | same | commerce 14 (10 gold, 4 culture), production 0, happy 2, no percent, no food; needs the Furnace |

## 3. Units: none

The task allows none. Candidates looked at and refused: Ama divers (they belong to the spare Pearl Culture, which is
not placed, and pearl divers belong to the Net's fisheries), a royal assayer or court jeweller (people of a workshop,
not units: the jewellers are in gp_names_RJ.tsv instead), treasure fleets (the Keel / Trek). No unit of this thread
would be honest.

## 4. Sources (every historical claim; second sources and corrections in `_work\factcheck_RJ.md`)

Technologies:
- TECH_HZ_GOLDSMITHING: Varna gold 4600-4200 BC (Wikipedia "Varna Necropolis", radiocarbon 4569-4340 BC); granulation in Sumer / Ur c. 2500 BC and Etruscan granulation (Wikipedia "Granulation (jewellery)"; Britannica "granulation"); touchstone in Theophrastus, On Stones c. 315 BC (Caley and Richards ed. 1956 - MEMORY); Lydian electrum coinage 7th c. BC (Britannica "coin"); Sardis refinery (see Sardis below). Quote: Exodus 31:4, KJV.
- TECH_HZ_ENAMELLING: Mycenaean enamelled rings from Cyprus, 13th-12th c. BC (Wikipedia "Cloisonne"; the text says "more than three thousand years ago"); Jingtai reign 1450-1457 (same); Limoges champleve on copper 12th c. to c. 1370 (Wikipedia "Limoges enamel"); Theophilus, De diversis artibus, c. 1100-1120 (Wikipedia "Theophilus Presbyter"); Geoffrey Plantagenet died 1151, enamel tomb plaque at Le Mans one of the earliest examples of European heraldry (Wikipedia "Geoffrey Plantagenet, Count of Anjou"). Quote: Suger's verse on the doors of Saint-Denis, "Mens hebes ad verum per materialia surgit", De administratione ch. 27 (Panofsky, Abbot Suger on the Abbey Church of St.-Denis, 1946) - MEMORY, for the reviewer.
- TECH_HZ_GEM_CUTTING: facet cuts (point, table, rose, brilliant) (Britannica "gem cutting" - MEMORY); Tavernier's six voyages 1630-1668 (Wikipedia "Jean-Baptiste Tavernier"); jewel bearings, English patent no. 371 of 1704 by Fatio de Duillier and Peter and Jacob Debaufre (Wikipedia "Jewel bearing"); "Brille" from beryl (Kluge, Etymologisches Woerterbuch - MEMORY). Quote: Measure for Measure II.1 (Folger edition).
- TECH_HZ_ROYAL_MANUFACTORIES: Gobelins bought 1662 (Wikipedia "Gobelins Manufactory"), edict of November 1667 (Britannica "Gobelins" - MEMORY); royal mirror-glass company 1665 with Venetian workers, Hall of Mirrors 1678-1684 (chateauversailles.fr - MEMORY); inspectors of manufactures under Colbert (Britannica "Colbert"); Meissen 1710 (Wikipedia "Meissen porcelain"), Imperial Porcelain Factory St Petersburg 1744, Vincennes to Sevres 1756 (Britannica). Quote: Wealth of Nations IV.8.
- TECH_HZ_SYNTHETIC_GEMS: Fremy and Feil 1877, Verneuil Fremy's assistant, announced 1902, published 1904, 1,000 kg in 1907 (Wikipedia "Verneuil method"); Czochralski 1916 (Wikipedia "Czochralski method"); Maiman's ruby laser 16 May 1960 (Wikipedia "Laser"). Quote: Pliny, Natural History 37.75, Bostock and Riley translation - wording returned by a summarising fetch of the Perseus text, NOT verified verbatim: for the reviewer.
- TECH_HZ_DIAMOND_SYNTHESIS: Tennant 1797; Hannay (1879-80, Glasgow), Moissan 1893; ASEA 16 February 1953, not reported; Hall 16 December 1954, announced 15 February 1955; CVD research from the early 1980s; 98 percent of industrial diamond synthetic (Wikipedia "Synthetic diamond", "Howard Tracy Hall"). Quote: Jeremiah 17:1, KJV (Tracy Hall's "My hands began to tremble" recollection was dropped: not found on the pages read).
- TECH_HZ_MICROGRAVITY_CRYSTAL_GROWTH: Skylab crystal-growth experiments 1973-74 (Wikipedia "Skylab": "crystal growth"); the M518 furnace and indium antimonide crystals (NASA SP-401 "Skylab, Our First Space Station", 1977 - MEMORY, for the reviewer); Spacelab from 1983; protein crystal growth on the Shuttle and the ISS (NASA protein crystal growth fact sheets - MEMORY). Quote: Outer Space Treaty (1967), Article I.

Buildings and wonders:
- BUILDING_HZ_GOLDSMITHS_WORKSHOP: Egyptian tomb paintings of goldsmiths with blowpipes (Old Kingdom tombs such as Mereruka's, Saqqara - MEMORY; the Rekhmire attribution was removed, not on the page read); statute of 1300 (28 Edw. I) sterling standard and the leopard's head (Wikipedia "Hallmark"); London goldsmith-bankers of the 17th century (Britannica "bank" - MEMORY).
- BUILDING_HZ_GOLD_REFINERY_OF_SARDIS: Lydian industrial area for parting electrum into gold and silver beside the Pactolus, excavated by Hanfmann's Harvard-Cornell expedition (Wikipedia "Sardis"); 1968, salt cementation, 6th c. BC (A. Ramage and P. Craddock, King Croesus' Gold, 2000 - MEMORY); Herodotus 1.50 (117 half-bricks, four of refined gold, a lion of refined gold; Godley trans.) - MEMORY, the Perseus page failed: for the reviewer.
- BUILDING_HZ_ENAMELLERS_WORKSHOP: Limoges champleve on copper, "Opus de Limogia", over 45 Becket caskets surviving (Wikipedia "Limoges enamel").
- BUILDING_HZ_PALA_D_ORO: first commissioned 976 under Pietro Orseolo, expanded 1105, enamels added 1209 probably from the Fourth Crusade, 1342 commission of Giovanni Paolo Boninsegna by Andrea Dandolo (doge from 1343), 187 enamels, 1,927 gems incl. 526 pearls, 334 cm wide, the weekday cover of 1345 (Wikipedia "Pala d'Oro"); Ordelafo Falier in 1105 (Britannica "Pala d'Oro" - MEMORY).
- BUILDING_HZ_LAPIDARY_MILL: water-powered cutting mills on the Nahe at Idar-Oberstein (Wikipedia "Idar-Oberstein"); grinders lying on benches at sandstone wheels (Historische Weiherschleife descriptions - MEMORY); Antwerp and Amsterdam diamond mills, the dop (Britannica "diamond cutting" - MEMORY).
- BUILDING_HZ_PEACOCK_THRONE: seven years, inaugurated March 1635, master goldsmith Said Gilani titled Bebadal Khan, Lahori's 100 lakh rupees, Tavernier 1665, Nader Shah 1739, murdered 1747, throne vanished (Wikipedia "Peacock Throne"); Agra as the place of the inauguration (MEMORY).
- BUILDING_HZ_PIETRE_DURE_WORKSHOP: founded 1588 at the behest of Ferdinando I, Cappella dei Principi (Wikipedia "Opificio delle pietre dure"); Castrucci workshop in Prague for Rudolf II; Florentine workers at the Gobelins (Wikipedia "Pietra dura" - MEMORY).
- BUILDING_HZ_GOBELINS_MANUFACTORY: Gobelin dyers mid-15th c., Flemish weavers under Henri IV (1602), Colbert 1662, Le Brun director 1663-1690, closed 1694, reopened for tapestry (Wikipedia "Gobelins Manufactory"; 1697 there, 1699 in other sources - the text says "a few years later"); edict of 1667, goldsmiths and cabinetmakers in the manufactory, History of the King tapestries (Britannica "Gobelins" - MEMORY).
- BUILDING_HZ_CAPSTONE_JEWEL: Green Vault 1723-1729, the green-painted columns, Dinglinger's Court at Delhi 1701-1708 with 4,909 diamonds, the Dresden Green 41 carats bought by Augustus III in 1742, Ivory Room and Amber Cabinet (Wikipedia "Green Vault").
- BUILDING_HZ_SYNTHETIC_RUBY_WORKS: Verneuil factories, output, jewel bearings (Wikipedia "Verneuil method", "Jewel bearing").
- BUILDING_HZ_DIAMOND_PRESS_WORKS: belt and cubic presses, HPHT conditions, industrial uses, 98 percent synthetic (Wikipedia "Synthetic diamond").
- BUILDING_HZ_ORBITAL_CRYSTAL_FURNACE, BUILDING_HZ_MICROGRAVITY_GEM_WORKS: extrapolations; the only historical claims (Skylab, Spacelab furnaces) as Microgravity Crystal Growth above; containerless (levitated) processing is a real laboratory method (electrostatic / acoustic levitators).

Re-home: BUILDING_HZ_MALACHITE_LAPIDARY_WORKS keeps its own text (round 7 TR); nothing new is claimed.

Great people (gp_names_RJ.tsv): dates from Britannica / Wikipedia biographies; none of the eleven is in
`names_existing_r11.tsv` or another staged gp file (searched 2026-11-28; Croesus, Theophrastus and Colbert exist
already and are NOT used).

## 5. Re-homes (rehome_RJ.tsv: 1)

BUILDING_HZ_MALACHITE_LAPIDARY_WORKS (TR, Romanticism) -> Royal Manufactories: `rehome_check_r11.py` SAFE-EARLIER
(1.5 columns earlier, nothing stranded; plan not final). Looked at and NOT proposed: Guild (Goldsmiths) (Banking,
live column 53 -> Goldsmithing 33: 20 earlier, outside -15), Opal Cutters / Coral Carvers (35 / 39 -> Gem Cutting
59: 20+ later, only a World Wonder may move that far), Bulk Diamond Plant (Graphene Alloys 120 -> Diamond Synthesis:
far earlier), Gemcutter / Jeweler (the player owns their technologies), Synthetic Diamond resource (resources are not
re-homed by the tools).

## 6. Doubts

- Three of seven technologies are PROVISIONAL (see Plan status). Gem Cutting sits in the Medieval era in the plan
  (drafted Renaissance); its texts fit either.
- Quotations for the reviewer: Suger (memory, standard Panofsky translation) and Pliny (summariser wording of the
  Bostock and Riley text). Memory facts are marked MEMORY in section 4.
- Pala d'Oro (value 7.15 vs 6.71) and Gobelins (6.1 vs 4.07) are close to / above the median; if the reviewer
  wants more margin, raise culture, not happiness.
- The model's value of the Synthetic Ruby Works (free Gemstone priced per city) overstates it; its real output is
  modest.

## 7. For other batches

- Resources (WM): Cultured Pearls (Pearl Culture, if placed), Synthetic Rubies, Orbital Crystals (space luxury).
- Civics (ID): Sumptuary Laws (luxury happiness capped, gold bonus); Luxury Trade.
- Stories (EA-EC): Croesus at Delphi, Nader Shah carries off the Peacock Throne (1739), Tavernier sells the great
  blue diamond to Louis XIV (1668), Verneuil's rubies fool the jewellers (avoid the Green Vault theft of 2019: recent
  crime).
- Wonders (PF / PB): Hall of Mirrors (Kiln or PF), Crown of the Andes (Popayan), Pectoral of Tolstaya Mogila.
- The Kiln (RK): Meissen, Sevres and mirror glass were deliberately left to it.
