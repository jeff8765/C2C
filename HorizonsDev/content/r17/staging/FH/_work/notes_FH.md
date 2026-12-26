# Batch FH - round 17 "Mosaic", Ancient II (columns 28-34): 24 items on 18 thin technologies

Author `r17-a2`, 2026-12-19. Plan rows: `R17\research\thin_techs_r17.tsv` batch FH. Generator `_work\gen_fh.py` (+ the
writer `_work\emit_r17a2.py`, same as FQ's), verifier `_work\verify_fh.py`, tech texts and unlocks `_work\techs_FH.txt`,
fetched sources `_work\src\` (Wikipedia plain extracts, `_work\fetch.py`; helper `_work\g.py`), value table
`_work\value_FH.tsv`, neighbours `_work\neigh_FH.md` (`_work\neigh.py FH`).

## 1. The list (one line per item)

| col | technology | Type | name | kind | gates | effect (one line) | real anchor |
|---|---|---|---|---|---|---|---|
| 28 | Candle Making | BUILDING_HZ_TALLOW_RENDERING_HOUSE | Tallow Rendering House | ordinary | - | suet melted down for candles and soap: +1 production, +2 gold, +1 commerce with Cow, Sheep, Pig | tallow rendering for moulded candles and soap |
| 28 | Divination | BUILDING_HZ_ORACLE_BONE_WORKSHOP | Oracle Bone Workshop | ordinary | - | Shang pyromancy on bone and shell: +2 research, +2 culture, +1 happy | Late Shang oracle bones, Anyang |
| 28 | Leisure | BUILDING_HZ_BANQUET_HALL | Banquet Hall | ordinary | - | feasts with music and dance: +2 happy, 1 Artist slot, Great Artist 1 | Standard of Ur (Peace side, c. 2550 BC); tomb of Nebamun (c. 1350 BC) |
| 29 | Matriarchy | BUILDING_HZ_MOTHERS_CLAN_HOUSE | Mothers' Clan House | ordinary | - | a house of families joined through the mothers: +2 food, +1 happy, +1 culture (rev1: re-told on Neolithic China / Lycia) | Haudenosaunee matrilineal longhouse |
| 29 | Matriarchy | BUILDING_HZ_LADY_PHYSICIANS_HALL | Lady Physicians' Hall | ordinary | - | women healers and the care of mothers: +2 health, less disease | Peseshet, Lady Overseer of the Lady Physicians (c. 2400 BC); Kahun Gynaecological Papyrus |
| 29 | Resurrection | BUILDING_HZ_OSIREION | Osireion | WW | - | Seti I's underground cenotaph for Osiris: +5 culture, +3 gold, +2 happy, +2 health, 1 Priest slot, Great Prophet 2, visitors | Osireion, Abydos, reign of Seti I (c. 1294-1279 BC) |
| 29 | Resurrection | BUILDING_HZ_FUNERARY_PAPYRUS_WORKSHOP | Funerary Papyrus Workshop | ordinary | - | Books of the Dead made to order: +2 gold, +2 culture, +1 happy, +1 commerce with Papyrus | Book of the Dead made to order in funerary workshops, New Kingdom on |
| 29 | Specialization | BUILDING_HZ_CRAFTSMENS_QUARTER | Craftsmen's Quarter | ordinary | - | each trade to its own street: +2 production, +5 percent production, +1 gold, 1 Engineer slot | division of labour in Sumer; Plato, Republic |
| 30 | Gears | BUILDING_HZ_SAQIYAH | Saqiyah | ordinary | - | animal-turned geared water wheel: +2 food, +1 production, +1 health, +1 food with Cow, Donkey | saqiyah / Persian wheel (Kush from the 3rd century BC) |
| 30 | Locks | BUILDING_HZ_STRONG_ROOM | Strong Room | ordinary | - | a locked store for the town's valuables: +10 percent gold, +3 gold, less crime | Nineveh lock; Egyptian wooden pin lock |
| 30 | Magic | BUILDING_HZ_EXORCISTS_HOUSE | Exorcist's House | ordinary | - | Mesopotamian ashipu healers: +1 health, +1 happy, 1 Priest slot, less disease | Mesopotamian ashipu |
| 30 | Monotheism | BUILDING_HZ_GREAT_TEMPLE_OF_THE_ATEN | Great Temple of the Aten | WW | - | Akhenaten's open-air temple of the sun disc: +5 culture, +3 gold, +3 happy, +2 food, 2 Priest slots, Great Prophet 2, visitors | Great Temple of the Aten, Amarna, reign of Akhenaten (18th Dynasty) |
| 30 | Patriarchy | BUILDING_HZ_TREASURY_OF_ATREUS | Treasury of Atreus | WW | - | the great beehive tomb of Mycenae: +5 culture, +3 gold, +2 production, +2 happy, Great Engineer 2, visitors | Treasury of Atreus, Mycenae, 1300-1250 BC |
| 30 | Patriarchy | BUILDING_HZ_MEGARON | Megaron | ordinary | - | the great hall of the house and its master: +1 happy, +1 culture, +1 gold, +1 production | Mycenaean megaron, Neolithic megaroid halls |
| 31 | Central Heating | BUILDING_HZ_ONDOL | Ondol | ordinary | - | kitchen smoke led under a stone floor: +2 health, +1 food, +1 production | Korean ondol (Sonbong c. 5000 BC; Unggi c. 1000 BC possible) |
| 31 | Hydraulic Mining | BUILDING_HZ_HUSHING_TANK | Hushing Tank | ordinary | hills near the city (PrereqOrTerrain) | a flood of stored water strips the hillside: +2 production, +2 gold, more with Gold Ore and Tin Ore; hills near the city | hushing (Pliny, Roman mines) |
| 31 | Karma | BUILDING_HZ_BRIHADARANYAKA_UPANISHAD | Brihadaranyaka Upanishad | WW | - | the oldest Upanishad, where deeds outlive death: +5 culture, +5 research, +2 happy, 2 Priest slots, Great Prophet 2, education | Brihadaranyaka Upanishad, c. 7th-6th century BC (estimates 900-600 BC) |
| 31 | Karma | BUILDING_HZ_FOREST_HERMITAGE | Forest Hermitage | ordinary | - | a retreat for ritual and reflection in the wilderness: +1 research, +2 culture, +1 happy, education (rev1) | dharamshala, pilgrims' rest house |
| 32 | Cloud Patterns | BUILDING_HZ_WEATHER_LOOKOUT | Weather Lookout | ordinary | coast | harbour watch on the sky for boats and fishers: +1 production, +2 gold, +1 happy, +1 food with Fish, Clam; coast | weather lore of sailors and shepherds; Theophrastus and Aratus on weather signs |
| 32 | Linguistics | BUILDING_HZ_ROYAL_ARCHIVES_OF_EBLA | Royal Archives of Ebla | WW | - | the palace library with the oldest bilingual word lists: +6 research, +4 culture, +2 gold, +1 happy, 2 Scientist slots, Great Scientist 2, education | Ebla tablets, Palace G, c. 2500-2250 BC |
| 32 | Linguistics | BUILDING_HZ_GRAMMARIANS_SCHOOL | Grammarians' School | ordinary | - | the formal study of language: +3 research, +1 culture, education | Panini, Ashtadhyayi; Vyakarana |
| 32 | Reincarnation | BUILDING_HZ_ORPHIC_INITIATION_HALL | Orphic Initiation Hall | ordinary | - | Greek mysteries of the soul's rebirth: +2 culture, +2 happy, 1 Priest slot | Orphic mysteries (6th-5th century BC on) |
| 32 | Reincarnation | BUILDING_HZ_PYTHAGOREAN_MEETING_HOUSE | Pythagorean Meeting House | ordinary | - | a fellowship that believed in the migration of souls: +2 research, +1 culture, +1 happy, +1 health (rev1) | Ashoka, Major Rock Edict 2 (care for men and cattle); Jain ahimsa |
| 34 | Earthen Dams | BUILDING_HZ_JAWA_DAM | Jawa Dam | WW | - | the oldest known dam, in the Black Desert: +5 food, +2 production, +3 health, +2 happy, +2 culture, Great Engineer 2 | Jawa, Jordan: oldest known dam, 3500-3400 BC |

Mix (4.3): 24 items = need 24; REG 18, WW 6 (a quarter). Need-2 rows with no World Wonder: Resurrection (Osireion +
ordinary), Patriarchy (Treasury of Atreus + Megaron), Karma (Brihadaranyaka Upanishad + ordinary), Linguistics (Royal
Archives of Ebla + ordinary). Matriarchy and Reincarnation have two ordinary buildings: no free real monument is a true
anchor for them (Tarxien Temples considered: its colossal statue is "seemingly genderless" in the source, so a
mother-goddess link would be forced - left out; the Orphic gold tablets and Pythagoras are Classical and not monuments).
Monotheism (need 1, the Pergamon Altar live) and Earthen Dams (need 1, Marib Dam live) take their one item as
a World Wonder because the defining real example is free (Great Temple of the Aten; Jawa, which the Earthen Dams
technology text itself names as the oldest dam).

## 2. Numbers (decision 4; `value_r17.py`: `VALUE: 24 buildings, 0 flagged, production share 0.44`)

Prices = house rule at cost_col (`cost_r17.py check`: 0 PRICE / WEAK lines): ordinary 168-200, World Wonder 1056-1200.
Targets per 1,000 iCost (ANC core): ordinary 20.0-32.5, World Wonder 14.7-23.5. Every item sits inside its band.
Production: 8 of 18 ordinary buildings carry production (Tallow Rendering House, Craftsmen's Quarter, Saqiyah, Megaron,
Ondol, Hushing Tank, Weather Lookout, Animal Hospital with Cow / Horse).

| item | kind | col | iCost | v/turn | per 1,000 | pct | live core neighbour of the same class (col, iCost, per 1,000, parts) |
|---|---|---|---|---|---|---|---|
| TALLOW_RENDERING_HOUSE | REG | 28 | 168 | 3.90 | 23.2 | 60 | Candlemaker's Shop (28, 168, 22.5, ExtraFreeBonuses 2.5; CommerceChanges 1.6; iHealth -1.2) |
| ORACLE_BONE_WORKSHOP | REG | 28 | 168 | 4.95 | 29.5 | 68 | Palace Garden (28, 168, 28.4, iHappiness 1.8; PropertyManipulators 1.5; iHealth 1.2) |
| BANQUET_HALL | REG | 28 | 168 | 5.38 | 32.0 | 74 | Palace Garden (28, 168, 28.4, iHappiness 1.8; PropertyManipulators 1.5; iHealth 1.2) |
| CLAN_MOTHERS_LONGHOUSE | REG | 29 | 176 | 4.35 | 24.7 | 62 | Brahmin Library (29, 200, 23.9, CommerceChanges 2.2; PropertyManipulators 1.3; SpecialistCou) |
| LADY_PHYSICIANS_HALL | REG | 29 | 176 | 4.79 | 27.2 | 65 | Luxury Furniture Workshop (29, 176, 29.3, BonusCommercePercentChanges 2.0; iHappiness 1.8; CommerceCha) |
| OSIREION | WW | 29 | 1056 | 19.24 | 18.2 | 62 | Gate of the Sun (29, 1056, 10.7, CommerceChanges 4.8; PropertyManipulators 3.4; iGreatPeopleR) |
| FUNERARY_PAPYRUS_WORKSHOP | REG | 29 | 176 | 4.95 | 28.1 | 66 | Luxury Furniture Workshop (29, 176, 29.3, BonusCommercePercentChanges 2.0; iHappiness 1.8; CommerceCha) |
| CRAFTSMENS_QUARTER | REG | 29 | 176 | 4.01 | 22.8 | 59 | Brahmin Library (29, 200, 23.9, CommerceChanges 2.2; PropertyManipulators 1.3; SpecialistCou) |
| SAQIYAH | REG | 30 | 184 | 5.35 | 29.1 | 67 | Sausage Shop (30, 184, 26.8, ExtraFreeBonuses 2.5; YieldChanges 1.0; CommerceChanges 0.8) |
| STRONG_ROOM | REG | 30 | 184 | 4.69 | 25.5 | 62 | Sausage Shop (30, 184, 26.8, ExtraFreeBonuses 2.5; YieldChanges 1.0; CommerceChanges 0.8) |
| EXORCISTS_HOUSE | REG | 30 | 184 | 5.91 | 32.1 | 75 | Magic Shop (30, 184, 32.1, BonusCommercePercentChanges 4.5; CommerceChanges 1.4) |
| GREAT_TEMPLE_OF_THE_ATEN | WW | 30 | 1104 | 21.12 | 19.1 | 68 | Antikythera Mechanism (30, 1104, 50.6, iFreeTechs 50.0; CommerceChanges 3.4; iGreatPeopleRateChange) |
| TREASURY_OF_ATREUS | WW | 30 | 1104 | 18.32 | 16.6 | 52 | Antikythera Mechanism (30, 1104, 50.6, iFreeTechs 50.0; CommerceChanges 3.4; iGreatPeopleRateChange) |
| MEGARON | REG | 30 | 184 | 4.25 | 23.1 | 59 | Sausage Shop (30, 184, 26.8, ExtraFreeBonuses 2.5; YieldChanges 1.0; CommerceChanges 0.8) |
| ONDOL | REG | 31 | 192 | 4.60 | 24.0 | 62 | Scriptorium (31, 192, 20.1, CommerceChanges 2.2; BonusHappinessChanges 0.9; SpecialistCo) |
| HUSHING_TANK | REG | 31 | 192 | 4.73 | 24.6 | 62 | Scriptorium (31, 192, 20.1, CommerceChanges 2.2; BonusHappinessChanges 0.9; SpecialistCo) |
| BRIHADARANYAKA_UPANISHAD | WW | 31 | 1152 | 17.92 | 15.6 | 52 | The Great Lighthouse (31, 1152, 17.0, iCoastalTradeRoutes 12.0; CommerceChanges 3.6; iGreatPeopleR) |
| PILGRIM_SHELTER | REG | 31 | 192 | 5.20 | 27.1 | 65 | Scriptorium (31, 192, 20.1, CommerceChanges 2.2; BonusHappinessChanges 0.9; SpecialistCo) |
| WEATHER_LOOKOUT | REG | 32 | 200 | 5.45 | 27.2 | 65 | Mine (Potash) (32, 200, 15.8, ExtraFreeBonuses 2.5; iHealth -1.2; YieldChanges 1.1) |
| ROYAL_ARCHIVES_OF_EBLA | WW | 32 | 1200 | 18.67 | 15.6 | 52 | The Great Lighthouse (31, 1152, 17.0, iCoastalTradeRoutes 12.0; CommerceChanges 3.6; iGreatPeopleR) |
| GRAMMARIANS_SCHOOL | REG | 32 | 200 | 4.27 | 21.4 | 54 | Mine (Potash) (32, 200, 15.8, ExtraFreeBonuses 2.5; iHealth -1.2; YieldChanges 1.1) |
| ORPHIC_INITIATION_HALL | REG | 32 | 200 | 5.33 | 26.6 | 64 | Mine (Potash) (32, 200, 15.8, ExtraFreeBonuses 2.5; iHealth -1.2; YieldChanges 1.1) |
| ANIMAL_HOSPITAL | REG | 32 | 200 | 5.10 | 25.5 | 62 | Mine (Potash) (32, 200, 15.8, ExtraFreeBonuses 2.5; iHealth -1.2; YieldChanges 1.1) |
| JAWA_DAM | WW | 34 | 1200 | 18.45 | 15.4 | 52 | Hadrian's Wall (33, 1404, 13.7, FreeBuilding 6.3; SpecialistYieldChanges 5.5; PropertyManipu) |

Notes on the numbers:
- No strong or empire-wide effect: every line is city-local (no Global* tag, no FreeBuilding, no player-wide tag).
  Flat production stays at 1-2 and ungated flat gold at 2-3 (Strong Room 3), the top of the live core scale of these
  columns, as the FQ review asked.
- Gates: Hushing Tank `PrereqOrTerrain` TERRAIN_HILL (construction-only, vicinity: the method needs a hillside);
  Weather Lookout `bWater` (coast). No resource gate. Bonus lines only add (`BonusYieldChanges`), all live before the
  building's column (TechCityTrade: Cow col 15, Sheep / Pig 16, Horse / Donkey 16, Papyrus 3, Fish / Clam 14, Gold Ore
  22, Tin Ore 30 = Bronze Working, before Hydraulic Mining at 31).
- Properties: Lady Physicians' Hall and Exorcist's House disease -1; Strong Room crime -1; Hushing Tank water pollution
  +1; Upanishad and Ebla education +2, Grammarians' School education +2; Osireion, Aten, Atreus tourism +2.
- Live buildings on the same technologies, and why ours is not a copy (4.2): Candlemaker's Shop (gives the Candles
  resource) - ours renders the fat, a supply trade (renamed from "Tallow Chandlery" for this reason); Pavilion (happy,
  health, culture) - Banquet Hall is happiness with an Artist slot and Great Artist points; Locksmith (crime, gold) -
  Strong Room is the locked store, with a gold modifier; Magic Shop (bonus commerce) - Exorcist's House is the healer
  priest; Hypocausts (Bricks + fuel gated; happy, health, -1 gold) - Ondol is the house's kitchen-flue floor with no
  happiness line (health, food, production); Cloud Observer's Hut (food, culture, education) - Weather Lookout is the
  coastal sky-watch for boats (production, gold, happiness, sea food); Animal Tamer Complex (Specialization) -
  Craftsmen's Quarter is the workshops' district.
- Life (4.7): no ObsoleteTech on any item; they stand beside the live buildings above and never retire. Retirement into
  a later core building was not set because none of these themes has a live successor chain except the Cloud
  Observer's Hut's (Weather Vanes), which belongs to the live hut.

## 3. Sources (fetched 2026-12-19 into `_work\src\`, Wikipedia plain extracts; `python -B g.py <file> "<regex>"`)

| item | page(s) | what was taken |
|---|---|---|
| Tallow Rendering House | Tallow | rendered beef, pork or mutton suet; cracklings / greaves; moulded candles, cheaper than wax; tallow dip, farthing / penny dip; soap (tallowate), frying, engine lubrication |
| Oracle Bone Workshop | Oracle_bone | ox scapula and turtle plastron, Late Shang c. 1250-1046 BC; questions on weather, crops, royal family, war; heat with a metal rod, cracks read and inscribed; Wang Yirong 1899; Anyang excavations 1928-1937, 20,000 pieces; earliest significant corpus of Chinese writing |
| Banquet Hall | Standard_of_Ur; Tomb_of_Nebamun | Peace side a banquet, seated participants raising cups, lyrist with a possible singer; tomb PG 779, king who died c. 2550 BC; Nebamun c. 1350 BC scribe and grain counter, dancing girls at a banquet, garden pond, fowling; British Museum |
| Clan Mothers' Longhouse | Longhouses_of_the_Indigenous_peoples_of_North_America | Haudenosaunee, People of the Longhouses; over 75 m long, 5-7 m wide; average 24.4 m, twenty or more families, mostly matrilineally related; matrilineal kinship, property through the maternal line, children in the mother's clan; central fires, smoke holes; palisades |
| Lady Physicians' Hall | Ancient_Egyptian_medicine | gynaecology and obstetrics primary; Kahun Gynaecological Papyrus c. 1825 BC oldest treatise; Peseshet c. 2400 BC, possibly first female doctor, "Lady Overseer of the Lady Physicians" (translation, stated as uncertain), stela in Akhethotep's tomb |
| Osireion | Osireion | cenotaph of Seti I behind his temple at Abydos; Seti c. 1294-1279 BC; lower level; limestone with sandstone facing, granite roof beams; island in a water channel at least 10.4 m deep, underground source, possible well; "Menmaatre is Beneficial to Osiris"; priests' graffiti "hidden place of the Underworld"; Strabo; Petrie and Murray 1902-1903 |
| Funerary Papyrus Workshop | Book_of_the_Dead | New Kingdom c. 1550 BC on; Spells of Coming Forth by Day; judgement before Osiris; produced to order by scribes; one deben of silver, perhaps half a labourer's annual pay; prefabricated in funerary workshops with spaces for the name; Papyrus of Ani |
| Craftsmen's Quarter | Division_of_labour | division of labour in Sumerian cities with growing trade and interdependence; Plato's Republic (farmer, builder, weaver, shoemaker) |
| Saqiyah | Sakia (Saqiyah) | Persian wheel; animals turn a horizontal wheel driving a vertical wheel by a shaft; pots on the rim or on a double chain (pot garland), 10-20 m lift; unlike a noria; possible origins Ptolemaic Egypt, Iran, Kush, India; Kush from the 3rd century BC; hundreds of thousands in the Nile valley |
| Strong Room | Lock_and_key (Lock (security device)) | locks over 6000 years; early example at Nineveh; Egyptian wooden pin lock (bolt, fixture, key; pins lifted from drilled holes) |
| Exorcist's House | Ašipu | ashipu = exorcist, priest and healer; diagnosis and treatment; ashiputu, incantations against sorcery and disease; texts ascribed to Enki-Ea; at the Assyrian court directed treatment, signs on the body, incantations with remedies; science, religion, witchcraft intertwined |
| Great Temple of the Aten | Great_Temple_of_the_Aten | Amenhotep IV / Akhenaten; Aten sun disc; closed worship of Amun-Ra, "seeming monotheism"; Amarna / Akhetaten; largest Aten temple north of the Central City; open-air, no roof; Per-Hai (House of Rejoicing), Gem-Aten six courts more open to light; altars and offering tables, magazines; dismantled and paved over after his death; Petrie 1890 |
| Treasury of Atreus | Treasury_of_Atreus | tholos at Mycenae 1300-1250 BC; largest and most elaborate Aegean tholos; corbelled dome largest until the Roman period, still the largest corbelled dome; inner lintel 8 m, c. 120 tons, heaviest Greek masonry piece; names attached in the 18th century; Mycenae's growing status |
| Megaron | Megaron | great hall of Mycenaean palaces; four columns, two-column porch, central open hearth, oculus; throne room of the wanax; Neolithic Thessaly; megaroid houses of Late Neolithic / Early Bronze Age; central room for ceremonies, other rooms residence |
| Ondol | Ondol | underfloor heating by wood smoke under a masonry floor; firebox usually the kitchen stove; stone piers, slabs, clay, oiled paper; separate chimney; Sonbong c. 5000 BC trace; Unggi c. 1000 BC possible |
| Hushing Tank | Hushing | flood of water to reveal veins; prospecting and exploitation; with fire-setting; Roman from the 1st century BC; Pliny, Natural History book 33: tanks and reservoirs fed by aqueduct, released by sluice gate; alluvial gold and tin |
| Brihadaranyaka Upanishad | Brihadaranyaka_Upanishad | composed c. 7th-6th century BC (estimates 900-600 BC), before Buddhism; Yajnavalkya; court of King Janaka of Mithila; Gargi Vachaknavi; Maitreyi dialogue on the Self; actions (karma) go on after death; those without desire go to Brahman |
| Pilgrim Shelter | Dharamshala_(type_of_building) | public rest house; like the sarai for caravans; built near pilgrimage sites, often remote; Nepal rest houses for pilgrims and locals; dharma + shala; many converted to shops and restaurants in the past century |
| Weather Lookout | Weather_lore | Theophrastus and Aratus, On Weather Signs and On Winds; clouds like black smoke; red sky at night (shepherd / sailor); lore on winds and clouds with some scientific basis |
| Royal Archives of Ebla | Ebla_tablets | 1,800 complete tablets, 4,700 fragments; Matthiae 1974-75, Tell Mardikh; c. 2500-2250 BC; fallen from burnt shelves of Palace G, fired by the blaze; shelved upright and angled; ritual, literary, pedagogical texts; bilingual Sumerian-Eblaite word lists, oldest known dictionaries |
| Grammarians' School | Panini (Pāṇini) | dated 6th-5th to 4th century BC; Ashtadhyayi, metalanguage and meta-rules, start of Classical Sanskrit; Vyakarana one of six Vedangas; "first descriptive linguist"; influence on Saussure, Bloomfield |
| Orphic Initiation Hall | Orphism_(religion); Metempsychosis | soul divine, imprisoned in the body; wheel of birth; uninitiated reborn indefinitely; Dionysian initiation, purification, ascetic piety, purer life higher rebirth; Orphic poetry 6th / 5th century BC; Plato's Orpheus-initiators; Pythagoras and initiation tradition |
| Animal Hospital | Edicts_of_Ashoka; Jainism | Major Rock Edict 2: medical treatment for men and for cattle; Ashoka 268-232 BC, Buddhist; royal kitchen killing cut; Pillar Edict 4 "better rebirth"; Jain ahimsa to all living beings, rebirth as animals |
| Jawa Dam | Jawa,_Jordan | Black Desert, late 4th millennium BC; basalt; Wadi Rajil winter floods; earthworks to reservoirs; three dams, two deflection, one reservoir dam; masonry gravity dam, oldest known, C-14 3500-3400 BC; Helms population 3,000-5,000; Helms excavations 1972-76 |

## 4. Doubts for the reviewer / coordinator

- Clan Mothers' Longhouse and Animal Hospital rest on anchors later than the Ancient era (Haudenosaunee longhouses;
  Ashoka's edicts, 3rd century BC). They are ordinary buildings, which carry no date rule; the texts give the dates.
- Pilgrim Shelter on Karma: the source ties the dharamshala to pilgrimage and dharma, not to karma itself; the text
  claims no karma link. A thin fit - a reviewer may prefer another ordinary building here.
- Weather Lookout on Cloud Patterns stands beside the live Cloud Observer's Hut of the same technology; kept apart by
  the coastal gate and different yields (see section 2).
- Ondol on Central Heating shares the idea of underfloor heating with the live Hypocausts; kept apart by its effects.
- Brihadaranyaka Upanishad (a work, c. 7th-6th century BC) on Karma, column 31: the technology's own text names the
  early Upanishads as the first scriptures of karma; read by the technology (ruling 10).
- Matriarchy and Reincarnation: two ordinary buildings each, no wonder (decision 8).

## Reviewer (r17-rev1, 2026-12-19)

See `review_FH.md`. Through `gen_fh.py` (old copy `gen_fh.py.pre_rev1`):
- Decision 14: Clan Mothers' Longhouse -> Mothers' Clan House (Neolithic China / Fujia c. 2700 BC / Herodotus on the
  Lycians; `src\rev_Matrilineality.txt`); Animal Hospital (Ashoka, 3rd c. BC) -> Pythagorean Meeting House (Croton c. 530 BC,
  Xenophanes' puppy; `src\rev_Pythagoreanism.txt`). Thin fit: Pilgrim Shelter -> Forest Hermitage (Aranyakas c. 700 BC,
  the karma-kanda; asrama = Vedic hermitage; `src\rev_Aranyaka.txt`, `src\Ashrama_stage_.txt`). Old claims released,
  new claimed; the source tables above still list the old anchors.
- Ondol: +2 health -> +1 health +1 gold, to sit beside the live Hypocausts (+1 health +1 happy) rather than over them.
- ObsoleteTech on 10 items, each at the tech of the live building of the same craft (review section 9).

