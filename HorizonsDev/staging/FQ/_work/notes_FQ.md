# Batch FQ - round 17 "Mosaic", Ancient I (columns 21-27): 22 items on 16 thin technologies

Author `r17-a2`, 2026-12-19. Plan rows: `R17\research\thin_techs_r17.tsv` batch FQ. Generator `_work\gen_fq.py` (+ the
writer `_work\emit_r17a2.py`), verifier `_work\verify_fq.py`, tech texts and unlocks `_work\techs_FQ.txt` (printed by
`_work\techdump.py FQ`), fetched sources `_work\src\` (Wikipedia plain extracts, `_work\fetch.py`; helper `_work\g.py`).

## 1. The list (one line per item)

| col | technology | Type | name | kind | gates | effect (one line) | real anchor |
|---|---|---|---|---|---|---|---|
| 21 | Bread Making | BUILDING_HZ_HEIT_EL_GHURAB | Heit el-Ghurab | WW | river | the pyramid builders' town: +4 food, +4 production, +1 happy, Great Engineer 2; river | workers' town of the Giza pyramids, 4th Dynasty (c. 2500 BC) |
| 21 | Caste System | BUILDING_HZ_ARTISANS_VILLAGE | Artisans' Village | NW | - | hereditary crews of craftsmen: +2 production, +2 culture, 1 Engineer slot, Great Engineer 2 | Deir el-Medina (Set Maat), New Kingdom |
| 21 | Caste System | BUILDING_HZ_MEDJAY_POST | Medjay Post | ordinary | - | desert police: crime -2 a turn | the Medjay (unit of this tech), police of Deir el-Medina |
| 21 | Consciousness | BUILDING_HZ_DREAM_INCUBATION_HALL | Dream Incubation Hall | ordinary | - | sleeping in a holy place for a dream: +1 happy, +1 health, 1 Priest slot | dream incubation in Egypt, Mesopotamia, Greece |
| 21 | Spinning | BUILDING_HZ_FLAX_RETTING_POND | Flax Retting Pond | ordinary | fresh water (bFreshWater, continuous) | fibre preparation: +2 production (+1 each with Flax, Hemp), +1 gold, water pollution +1; fresh water | retting of flax and hemp |
| 22 | Ancestor Worship | BUILDING_HZ_HAL_SAFLIENI_HYPOGEUM | Hal Saflieni Hypogeum | WW | - | underground sanctuary of the dead: +5 culture, +3 happy, Great Prophet 2, visitors | Hal Saflieni, Malta, c. 4000-2500 BC |
| 22 | Ancestor Worship | BUILDING_HZ_ANCESTRAL_HALL | Ancestral Hall | ordinary | - | the lineage honours its forebears: +2 culture, +1 happy, 1 Priest slot | ancestor veneration in China |
| 22 | Polytheism | BUILDING_HZ_WHITE_TEMPLE_OF_URUK | White Temple of Uruk | WW | - | the shining temple on its terrace: +4 culture, +3 gold, +3 happy, 1 Priest slot, Great Prophet 1, visitors | Anu district, Uruk, late 4th millennium BC |
| 22 | Polytheism | BUILDING_HZ_VOTIVE_STATUE_WORKSHOP | Votive Statue Workshop | ordinary | - | carvers of praying figures: +2 production, +1 gold, +1 culture | Tell Asmar Hoard (Early Dynastic) |
| 23 | Standardization | BUILDING_HZ_RATION_BOWL_WORKSHOP | Ration Bowl Workshop | ordinary | - | mould-made bowls of one measure: +1 food, +2 production, +1 gold | bevelled-rim bowls of the Uruk period |
| 24 | Lead Working | BUILDING_HZ_CUPELLATION_HEARTH | Cupellation Hearth | ordinary | - | silver parted from lead: +1 production, +2 gold (+1 commerce each with Silver Ore, Lead Ore), air pollution +1 | cupellation, 4th millennium BC on |
| 24 | Negotiation | BUILDING_HZ_KARUM_OF_KANESH | Karum of Kanesh | WW | - | a merchants' quarter abroad: +2 trade routes, +50 percent trade route yield, +6 gold, 2 Merchant slots, Great Merchant 2 | Kultepe / Kanesh, Old Assyrian period |
| 24 | Pulley | BUILDING_HZ_HOISTING_YARD | Hoisting Yard | ordinary | - | blocks and tackle for builders: +2 production, +1 gold, +10 percent defence | pulley, Egypt 12th Dynasty / Mesopotamia |
| 24 | Pulley | BUILDING_HZ_DRAW_WELL | Draw Well | ordinary | - | rope and wheel over a well shaft: +2 health, +1 food | wells (Kissonerga-Mylouthkia ...) and the pulley |
| 25 | Folk Medicine | BUILDING_HZ_HEALING_WELL | Healing Well | ordinary | - | a spring visited for cures: +1 health, +2 happy | holy wells, rag trees |
| 25 | Fire-Setting | BUILDING_HZ_GREAT_ORME_MINES | Great Orme Mines | WW | hills near the city (PrereqOrTerrain) | the great Bronze Age copper mine: +7 production, +3 gold, +2 production more with Copper Ore, Great Engineer 2; hills near the city | Great Orme, Llandudno, Wales, 1700-1400 BC |
| 27 | Falconry | BUILDING_HZ_HAWK_MEWS | Hawk Mews | ordinary | - | hawks kept, moulted and trained: +2 food, +1 happy | the mews (from muer, to moult) |
| 27 | Falconry | BUILDING_HZ_GRAND_FALCONERS_OFFICE | Grand Falconer's Office | NW | - | the court's master of hawks: +4 culture, +2 happy, +2 experience for recon units | Grand Falconer of France |
| 27 | Abacus | BUILDING_HZ_EXCHEQUER | Exchequer | NW | - | royal accounts on a counting cloth: +6 gold, +20 percent gold, -25 percent maintenance | the English Exchequer (chequered cloth) |
| 27 | Piracy | BUILDING_HZ_RAIDERS_BEACH_CAMP | Raiders' Beach Camp | ordinary | coast | sea raiders' base: +2 production, +2 gold, +2 experience for ships; coast | Lukka and Sea Peoples raids |
| 27 | Piracy | BUILDING_HZ_PLUNDER_MARKET | Plunder Market | ordinary | - | spoils sold on: +3 gold, +1 trade route, +1 happy, crime +1 | ancient piracy (Sea Peoples; early Greek raiding, Homer) |
| 27 | Soap Making | BUILDING_HZ_WOOL_SCOURING_YARD | Wool Scouring Yard | ordinary | - | raw wool washed with alkali: +2 production, +2 gold, +1 production more with Sheep, water pollution +1 | scouring (textiles), soapwort |

## 2. Numbers (after review r17-rev1, see `_work\review_FQ.md`; decision 4; value tool `value_r17.py`, table `_work\value_FQ.tsv`; neighbours `_work\neigh_FQ.md`)

Prices = house rule at cost_col (`cost_r17.py check`: 0 PRICE / WEAK lines). Targets per 1,000 iCost (ANC core): ordinary
20.0-32.5, National Wonder 18.0-27.7, World Wonder 14.7-23.5 (1.6 x median). Every item sits inside its band; value tool
`VALUE: 22 buildings, 0 flagged`, production share 7 of 14 ordinary = 0.50.

| item | kind | col | iCost | v/turn | per 1,000 | pct | live core neighbour of the same class (col, iCost, per 1,000, parts) |
|---|---|---|---|---|---|---|---|
| HEIT_EL_GHURAB | WW | 21 | 750 | 12.65 | 16.9 | 52 | Great Bath of Mohenjo-daro (21, 750, 14.5, iGreatPeopleRateChange 3.8; PropertyManipulators 3.4; Commer) |
| ARTISANS_VILLAGE | NW | 21 | 250 | 6.53 | 26.1 | 75 | Strategic Grain Reserve (21, 250, 108.6, FreeBuilding 10.9; iGlobalHealth 8.8; iGreatPeopleRateChange) |
| MEDJAY_POST | REG | 21 | 125 | 3.75 | 30.0 | 70 | Puppet Theater (21, 125, 21.5, iHappiness 1.8; CommerceChanges 0.6; PropertyManipulators 0.) |
| DREAM_INCUBATION_HALL | REG | 21 | 125 | 3.62 | 29.0 | 67 | Puppet Theater (21, 125, 21.5, iHappiness 1.8; CommerceChanges 0.6; PropertyManipulators 0.) |
| FLAX_RETTING_POND | REG | 21 | 125 | 3.68 | 29.4 | 68 | Puppet Theater (21, 125, 21.5, iHappiness 1.8; CommerceChanges 0.6; PropertyManipulators 0.) |
| HAL_SAFLIENI_HYPOGEUM | WW | 22 | 792 | 14.87 | 18.8 | 68 | Great Bath of Mohenjo-daro (21, 750, 14.5, iGreatPeopleRateChange 3.8; PropertyManipulators 3.4; Commer) |
| ANCESTRAL_HALL | REG | 22 | 132 | 3.58 | 27.1 | 65 | Mine (Diamond) (22, 132, 26.9, CommerceChanges 4.8; iHealth -1.2) |
| WHITE_TEMPLE_OF_URUK | WW | 22 | 792 | 16.49 | 20.8 | 72 | Great Bath of Mohenjo-daro (21, 750, 14.5, iGreatPeopleRateChange 3.8; PropertyManipulators 3.4; Commer) |
| VOTIVE_STATUE_WORKSHOP | REG | 22 | 132 | 3.60 | 27.3 | 65 | Mine (Diamond) (22, 132, 26.9, CommerceChanges 4.8; iHealth -1.2) |
| RATION_BOWL_WORKSHOP | REG | 23 | 139 | 4.00 | 28.8 | 67 | Grove (Walnut) (23, 139, 31.7, YieldChanges 2.1; iHealth 1.2; CommerceChanges 0.8) |
| CUPELLATION_HEARTH | REG | 24 | 146 | 3.16 | 21.7 | 56 | Mine (Zinc) (24, 146, 21.6, ExtraFreeBonuses 2.5; iHealth -1.2; YieldChanges 1.1) |
| KARUM_OF_KANESH | WW | 24 | 876 | 13.05 | 14.9 | 52 | Mesa Verde (24, 876, 18.1, iDefense 5.0; CommerceChanges 3.6; PropertyManipulators 3.4) |
| HOISTING_YARD | REG | 24 | 146 | 3.50 | 24.0 | 62 | Ziggurat (24, 146, 23.7, SpecialistCounts 1.2; CommerceChanges 1.2; PropertyManipulat) |
| DRAW_WELL | REG | 24 | 146 | 3.50 | 24.0 | 62 | Ziggurat (24, 146, 23.7, SpecialistCounts 1.2; CommerceChanges 1.2; PropertyManipulat) |
| HEALING_WELL | REG | 25 | 153 | 4.75 | 31.1 | 72 | Salt Flat Quarry (25, 153, 31.4, TerrainYieldChanges 4.8) |
| GREAT_ORME_MINES | WW | 25 | 918 | 13.70 | 14.9 | 52 | Mesa Verde (24, 876, 18.1, iDefense 5.0; CommerceChanges 3.6; PropertyManipulators 3.4) |
| HAWK_MEWS | REG | 27 | 160 | 3.75 | 23.4 | 60 | Farm - Crop (Cabbage) (27, 160, 20.6, iHealth 1.2; YieldChanges 1.0; CommerceChanges 0.8) |
| GRAND_FALCONERS_OFFICE | NW | 27 | 320 | 6.15 | 19.2 | 50 | Heroic Epic (33, 450, 14.1, CommerceChanges 2.4; iMilitaryProductionModifier 2.1; iGreat) |
| EXCHEQUER | NW | 27 | 320 | 5.85 | 18.3 | 50 | Heroic Epic (33, 450, 14.1, CommerceChanges 2.4; iMilitaryProductionModifier 2.1; iGreat) |
| RAIDERS_BEACH_CAMP | REG | 27 | 160 | 4.20 | 26.2 | 64 | Farm - Crop (Cabbage) (27, 160, 20.6, iHealth 1.2; YieldChanges 1.0; CommerceChanges 0.8) |
| PLUNDER_MARKET | REG | 27 | 160 | 3.75 | 23.4 | 60 | Farm - Crop (Cabbage) (27, 160, 20.6, iHealth 1.2; YieldChanges 1.0; CommerceChanges 0.8) |
| WOOL_SCOURING_YARD | REG | 27 | 160 | 3.93 | 24.6 | 62 | Farm - Crop (Cabbage) (27, 160, 20.6, iHealth 1.2; YieldChanges 1.0; CommerceChanges 0.8) |

Notes on the numbers:
- Strong or empire-wide effects: none. Every effect is city-local (the Grand Falconer's recon experience is
  `UnitCombatFreeExperiences`, city-local by the memory note's list; no Global* tag, no FreeBuilding).
- Gates: Heit el-Ghurab `bRiver` (the Nile town; construction-only), Flax Retting Pond `bFreshWater` (continuous; a pond
  needs water), Great Orme Mines `PrereqOrTerrain` TERRAIN_HILL (vicinity, construction-only), Raiders' Beach Camp
  `bWater` (coast). No resource gate in the batch; bonuses only make buildings better (`BonusYieldChanges`: Flax / Hemp
  trade at Weaving, Sheep at Canine Domestication, Silver Ore at Mining, Lead Ore at Lead Working, Copper Ore at Copper
  Working - all at or before the items' columns except Copper Ore, which merely waits for Copper Working; read from
  `Assets\XML\Terrain\CIV4BonusInfos.xml` TechCityTrade).
- Crime: Medjay Post -2 a turn; Plunder Market +1 (the model prices one crime point at about 1.8 value a turn, so the
  market's gold carries it). Pollution: Flax Retting Pond and Wool Scouring Yard water pollution +1, Cupellation Hearth
  air pollution +1 (sources: water retting "produces more pollution"; litharge fumes).
- Life (4.7): no item has an ObsoleteTech - they stand beside the live buildings of their themes and never retire, as
  most live Ancient core buildings of these columns run to late eras (Bakery to Mind Uploading). Stands beside:
  Medjay Post beside the live Watch Tower / later police line; Draw Well beside Town Well (Masonry, needs Stone or
  Bricks; the Draw Well needs nothing and gives health and food, the Town Well fresh water); Healing Well beside
  Acupuncturist's Shop; Hawk Mews beside Falconer / Falconry School (Feudalism); Raiders' Beach Camp and Plunder Market
  before the live Pirate's Cove (Naval Cannon, civic-gated); Cupellation Hearth beside Smelter (Lead) / Smith (Lead);
  Wool Scouring Yard beside Soap Maker, Spinners' Workshop. If the coordinator wants retirement into core replacement
  buildings, the natural targets are not in XR's list for these themes - left open.
- Mix (4.3): need-2 rows with ww_now 0 - Caste System (NW + ordinary), Ancestor Worship (WW + ordinary), Polytheism
  (WW + ordinary), Falconry (NW + ordinary); Pulley and Piracy have two ordinary buildings: no true Bronze Age monument
  of the pulley or of piracy was found free (Medinet Habu = live Temple of Ramesses III, col 40; Treaty of Kadesh live).

## 3. Sources (all fetched 2026-12-19 into `_work\src\`, Wikipedia plain extracts; `python -B g.py <file> "<regex>"`)

| item | page(s) | what was taken |
|---|---|---|
| Heit el-Ghurab | Heit_el-Ghurab | Wall of the Crow; 4th Dynasty, 4,500 years; seal impressions name Khafre and Menkaure; AERA / Mark Lehner since 1988; galleries for up to 40 workers; industrial bakeries = dozens of household-size kitchens, querns; 11 cattle, 30 sheep and goats a day (Redding); state logistics hub; left and stripped after Menkaure |
| Artisans' Village | Deir_el-Medina | west bank opposite Luxor; Set Maat, Servants in the Place of Truth; first remains Thutmose I; about 68 houses; left / right gangs with foremen; rations up to three times farm labourers; posts passed down through generations; strike under Ramesses III; thousands of ostraca |
| Medjay Post | Medjay; Deir_el-Medina | Nubian people of the Eastern Desert; Weni under Pepi I; Ta-Seti, Land of the Bow, archers; New Kingdom: occupational title for policemen / desert rangers; at Deir el-Medina they kept law and order and controlled access to the tombs |
| Dream Incubation Hall | Dream_incubation | sleeping at sacred sites for healing or inspired dreams, above all in the Greek and Roman worlds; Aristotle's Sardinian custom of sleeping beside the heroes; modern study (Barrett, artists and scientists) |
| Flax Retting Pond | Retting; Flax | water retting: stems submerged, anaerobic bacteria degrade pectin, days (dew retting 2-5 weeks), more pollution and lingering smell; flax, hemp, nettles, jute; flax domesticated in the Fertile Crescent; Catalhoyuk flax fabric c. 9,000 years |
| Hal Saflieni Hypogeum | Hal_Saflieni_Hypogeum | 1902 discovery by workers cutting cisterns, Paola; three levels in globigerina limestone; used c. 4000-2500 BC; remains of about 7,000 people; red ochre spirals and honeycombs; Oracle Room resonance; Sleeping Lady; lintels and doorways; 80 visitors a day, microclimate regulated |
| Ancestral Hall | Ancestor_veneration_in_China | Xia, Shang, Zhou; "bedrock faith of the Chinese"; lineage societies with ancestral shrines; male line, genealogy books; elders and parents represent the family; Zhou texts on scent and smoke |
| White Temple of Uruk | Anu_ziggurat; Uruk | Uruk the largest urban area around 3100 BC; Eanna (Inanna) and the Anu district, a single massive terrace, 14 building phases; White Temple in the late 4th millennium BC (Uruk IV / III dates differ in the page - text says "towards the end of the fourth millennium"); elevated 21 m, gypsum plaster reflecting sunlight, seen far across Sumer; limestone-paved stairway; no evidence Anu was worshipped there |
| Votive Statue Workshop | Tell_Asmar_Hoard | 1933-34 season, Frankfort, Oriental Institute; twelve statues under the floor of the Abu temple at Tell Asmar / Eshnunna, stacked beside the altar; Early Dynastic c. 2900-2550 BC; 21-72 cm; mostly gypsum; eyes of shell and black limestone, one with lapis pupils; inscriptions = surrogates for worshippers; Frankfort's burial-of-old-statues view |
| Ration Bowl Workshop | Beveled_rim_bowl | three quarters of Uruk-culture ceramics; first found at Susa 1897; mould theory; Chogha Mish volumes cluster at 700 ml; ration-measure reading and the bread alternative |
| Cupellation Hearth | Cupellation | silver in galena / cerussite; first silver in Anatolia and Mesopotamia 4th-3rd millennium BC; since the Early Bronze Age from smelted lead ores; 960-1000 C oxidising; litharge absorbed by the hearth; Laurion and the 200 triremes by 480 BC; fire assay of metal for jewellery and coins |
| Karum of Kanesh | Kultepe | 20 km NE of Kayseri; karum = trading district, early 2nd millennium BC; administrative and distribution centre of the Assyrian colony network; trade run by families; over 23,000 tablets; trade between colony and Assur and with local people; Zizizi the moneylender; oldest record of an Indo-European language |
| Hoisting Yard | Pulley | earliest pulleys Egypt 12th Dynasty (1991-1802 BC) and Mesopotamia early 2nd millennium BC; Hero: one of six simple machines; block and tackle; Plutarch's Archimedes and the laden ship |
| Draw Well | Well; Pulley | Kissonerga-Mylouthkia well c. 8400 BC, 8 m; Linear Pottery wood-lined wells c. 5300 BC; buckets raised mechanically or by hand |
| Healing Well | Holy_well | healing qualities through a guardian spirit or saint; ritual and pilgrimage, prayers and votive offerings; clootie wells; nymphaea; Swallowhead Springs near Silbury Hill |
| Great Orme Mines | Great_Orme | limestone headland by Llandudno; dolomite-hosted copper ore; Bronze Age mines from about 4,000 years ago; malachite with stone and bone tools; most productive 1700-1400 BC; by 1600 BC no other British copper mine open; up to 1,760 t copper, about 2,000 t of bronze; reopened late 17th century |
| Hawk Mews | Mews; Falconry | mews from French muer, to moult; King's Mews at Charing Cross from 1377; word passed to stables; falconers still use it; falconry possibly Mesopotamian c. 2000 BC, Chinese records 680 BC; UNESCO 2010 |
| Grand Falconer's Office | Grand_Falconer_of_France | Master Falconer of the King 1250; Grand Falconer from 1406; a Great Office of the Maison du Roi; organised the royal hunt and cared for the birds; right to set a falcon on the king's hand; honorary from Louis XIV, aviary kept as a symbol of power; to the Revolution |
| Exchequer | Exchequer | Easter and Michaelmas accounts of sheriffs and bailiffs; Dialogus de Scaccario (late 1170s): table 10 x 5 ft, raised lip, black chequered cloth, counters; named from the chessboard; first recorded 1110; Normandy by 1180, Scotland c. 1200, Ireland 1210 |
| Raiders' Beach Camp | Sea_Peoples | raids c. 1200 BC; Lukka, Peleset, Sherden; Medinet Habu reliefs of Ramesses III; Sherden attack on the Delta in Ramesses II's second year, pirates captured; Tanis stela on the continuous threat to the coasts |
| Plunder Market | Piracy | definition (robbery by ship-borne attackers, cargo, valuables, hostages); earliest documented piracy 14th century BC, Sea Peoples; pre-classical Greeks condoned piracy, "an entirely honourable way of making a living", normal in the Iliad and Odyssey |
| Wool Scouring Yard | Scouring_(textiles); tech pedia of Soap Making (game text) | greasy wool, grease / yolk of sweat, oil, lanolin; alkali turns fats into soluble salts; lant (stale urine) and lixivium (wood-ash lye) the earliest agents; scouring part of fulling; Egyptian soap-like substance used to prepare wool (the live tech text) |

## 4. Doubts for the reviewer / coordinator

- Great Orme Mines sits on Fire-Setting (the tech that leads to Bronze Working). The fetched pages do NOT say that
  fire-setting was used at the Great Orme (they say stone and bone tools); the text makes no such claim. The fire-setting
  page names Bronze Age fire-setting at Schwaz-Brixlegg and in County Cork (Mount Gabriel), none of them a free famous
  monument. If the reviewer wants a stricter theme, the item can move to a later copper technology only by changing its
  home (it must stay on a plan row of FQ).
- Exchequer (an NW on Abacus) is anchored on a medieval English office; NWs carry no date rule, and the counting cloth is
  the abacus. Grand Falconer's Office likewise medieval French.
- Heit el-Ghurab gets `bRiver`; the Nile town fits, but it narrows the AI's choice. Drop the gate if reviewers prefer.
- Plunder Market's crime is small on purpose (the model's crime price is steep).

## 5. Reviewer

Reviewed by r17-rev1 on 2026-12-19: see `review_FQ.md` (Hoisting Yard re-balanced away from the live Pulley Wheel, Plunder Market and Karum of Kanesh spread, two icon briefs).

Renames by r17-rev1 (decision 14): Exchequer -> Royal Counting Table, Grand Falconer's Office -> Royal Hawk House; obsolescence added - see review_FQ.md 9-10.
