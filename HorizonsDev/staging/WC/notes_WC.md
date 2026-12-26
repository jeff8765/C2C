# Batch WC - twenty-four native cultures (round 8 "Crescendo")

Author `r8-wc`, 2026-11-14. Guide section 12 item 2; ENGINE_FACTS_R8_WORLD Q6 + 3.9; ENGINE_FACTS_R8_UNITS 7.
Nothing outside `HZ\staging\WC` was written; the game was not started.

## Files

| file | what |
|---|---|
| `_work\wc_table.py` | THE table: every name, number and text (24 culture rows) |
| `_work\gen_wc.py` | writes all XML, the text file and `art_WC.tsv` from the table; prints a summary |
| `_work\verify_wc.py` | the batch checker (rules B1-B10 in its docstring); exit 1 on a failure |
| `_work\diff_wc.txt` | every tag in which a unit differs from the live unit it copies (written by the generator) |
| `Modules\Horizons\Horizons_WC_CIV4BuildingInfos.xml` | 24 culture wonders `BUILDING_HZ_CULTURE_<X>` |
| `Modules\Horizons\Horizons_WC_CIV4BonusInfos.xml` | 24 culture resources `BONUS_HZ_<X>` |
| `Modules\Horizons\Horizons_WC_CIV4ArtDefines_Bonus.xml` | their art defines (no model, glyph 145) |
| `Modules\Horizons\Horizons_WC_CIV4UnitCombatInfos.xml` | 24 culture unit combats `UNITCOMBAT_HZ_CULTURE_<X>` |
| `Modules\Horizons\Horizons_WC_CIV4UnitInfos.xml` | 24 culture units `UNIT_HZ_<NAME>` |
| `Modules\Horizons\Horizons_WC_CIV4ArtDefines_Unit.xml` | 24 unit art defines (live models, own buttons) |
| `XML\GameText\Modules\Horizons\Horizons_WC_CIV4GameText.xml` | 192 text keys |
| `art_WC.tsv` | 48 icon requests (24 culture wonders, 24 units) |

Last lines (after the review fixes, 2026-11-15):
* `validate_r8` (through the reviewer's wrapper `content\r8\review\_work\r8-rev-world\run_val8.py staging\WC`, because
  `validate_r8.py` itself crashes today) -> `ERRORS: 0   WARNINGS: 24` - the 24 are the decided "no splash" warnings.
* `python _work\verify_wc.py` -> `verify_wc: 2195 checks passed, 0 failed`.
* `python content\r8\research\coordinator\names_r8.py --batch WC --exact` -> `batch WC: 0 clash(es)`.

## How a culture is built (READ from the live files; identical for all 24)

Template = `BUILDING_CULTURE_MAORI` / `BONUS_MAORI` / `ART_DEF_BONUS_MAORI` / `UNITCOMBAT_CULTURE_MAORI` / `UNIT_TEWHATEWHA`
(`Assets\Modules\Cultures\*`, `Assets\XML\Art\Culture_CIV4ArtDefines_Bonus.xml`). A census of all 399 live culture
wonders (my scratch script; columns region / tech / vicinity / features / effects / units) showed that every live culture
wonder has the same effect (+1 culture and one copy of its culture resource) and the same fixed tags; they differ only in
region pair, technology, vicinity resource and an optional feature / terrain / coast condition. 43 live ones add
`BuildingProductionModifiers` toward famous wonders of their nation and 2 a civic - none of the closest models of my
cultures does, so none of mine does.

* Wonder: `bNoLimit`, `SPECIALBUILDING_C2C_CULTURE`, `MAPCATEGORY_EARTH`, `PrereqTech`, optional `bWater`,
  `RawVicinityBonus`, optional `PrereqOrFeature` / `PrereqOrTerrain` (live syntax), `PrereqInCityBuildings`
  `BUILDING_C_AC_<REGION>` + `BUILDING_C_L_<REGION>`, `iCost` = World Wonder x6 of the base at the tech's `cost_col`
  (house rule; live culture wonders are x6 at their grid column), +1 culture, `ExtraFreeBonuses` own bonus x1,
  `iConquestProb 100`, `iHurryCostModifier 200`, `bNukeImmune`, `iMaxGlobalInstances 1`. Added `<Strategy>` (pack
  rule 1.3; safe, memory `c2c-xml-validation-gotchas`). The checker compares the tag set with the Maori entry (B3).
* Resource: `BONUSCLASS_CULTURE`, the shared pedia `TXT_KEY_BONUS_CULTURE_PEDIA` (all live culture resources use it),
  own art define, `<TechReveal>NONE</TechReveal><TechCityTrade>NONE</TechCityTrade>` - as 191 of the 399 live culture
  resources (e.g. BONUS_BATEK; the other 208 omit the tags; the engine reads both as no tech - review WC finding 2), so
  the resource works from the moment the wonder stands. Checker B6 compares the tag list with BONUS_BATEK.
* **Glyph:** all 400 live culture art defines use `FontButtonIndex 145` (checked by verify_wc B6 against the live file)
  - one shared cell, never shown on the map because culture resources are not placed. Mine use 145 too, `NIF
  Art/Empty.nif` as live. `core_units.font_plan` leaves a cell that already holds a glyph alone ("shared"), so the font
  unit paints nothing for this batch. The resource's `<Button>` = the culture wonder's icon (live culture resources
  also reuse their wonder's picture), so the painter has one picture per culture.
* Unit combat: `CultureType` = own resource; button = the wonder's icon. The engine gives every unit whose
  `BonusType` is a BONUSCLASS_CULTURE resource the matching culture sub-combat (`CvUnitInfo::doPostLoadCaching`,
  `SRC\CvUnitInfo.cpp` 5935-5960, READ). 338 of the 399 live cultures have one. Module unit-combat files load like every
  class info: `modules\*_CIV4UnitCombatInfos.xml` (`CvXMLLoadUtility::LoadGlobalClassInfo`, `SRC\CvXMLLoadUtilitySet.cpp`
  817 and 1817, READ; the live `Cultures_CIV4UnitCombatInfos.xml` is loaded the same way).
* Unit: a deep copy of a live CULTURE unit of the same role (checker B8 proves the clone's BonusType is a culture
  resource), with Type, texts, `Help` (new: the pack writes a Help for every unit), `BonusType` = own resource, mesh
  group 0 = own art define (copy of a live define, new Type + Button only). Where I moved the technology, the cost is the
  clone's cost scaled by the median unit cost of the two columns (`cost_levels_r8.tsv`); strength unchanged. Every
  difference is listed in `_work\diff_wc.txt`. Checker B8: upgrade targets live and not earlier, ObsoleteTech after the
  tech, extra `TechTypes` not later, model present in the validator's art index.

## What was made

| culture (key) | region | model culture | tech (cost_col) | vicinity, condition | iCost | unit (role, clone, art model, tech) |
|---|---|---|---|---|---|---|
| Majapahit (MAJAPAHIT) | Oceanian | SUNDANESE | Vassalage (42) | Rice, coast | 1800 | Bhayangkara Guard (law, PETRA_GUARD, Taruma Warrior, Warrants and Decrees) |
| Bugis | Oceanian | TAGALOG | Navigation (53) | Prime Timber, coast | 2640 | Padewakang (ship, BILOG, Bilog, Compass) |
| Lapita | Oceanian | BATEK | Pottery (21) | Fish, coast | 750 | Lapita Voyaging Canoe (ship, CATAMARAN, Outrigger, Sailing) |
| Shawnee | N. American | CHEROKEE | Diplomacy (35) | Deer, forest | 1404 | Shawnee Riflemen (gun, CHEROKEE_RIFLEMAN, same, Flintlock) |
| Muscogee | N. American | MISSISSIPPIAN | Ceremony (25) | Corn | 918 | Stickball Players (entertainer, TESHUB_PRIEST, same, Athletics; 151 -> 170) |
| Tlingit | N. American | HAIDA | Carpentry (12) | Fish, coast, forest | 408 | Tlingit Armored Warriors (melee, NOOTKA_CLUBMAN, same, Woodworking) |
| Mi'kmaq (MIKMAQ) | N. American | HAIDA | Bark Working (7) | Sea Lion and Seal, coast | 240 | Mi'kmaq Moose Hunters (hunter, SEAL_HUNTER, same, Hunting) |
| Tiwanaku | S. American | WARI | Irrigation (26) | Potatoes | 960 | Raised-Field Farmers (worker, RIVER_WORKER, same, Irrigation) |
| Marajoara | S. American | GUYANESE | Sculpture (26) | Fine Clay, coast | 960 | Marajoara Potters (trade, FIGURINE_POTTER, same, Pottery; cost 47 -> 85, hurry 36 -> 65, trade 25 -> 45) |
| Paracas | S. American | NAZCA | Textile Loom (25) | Cotton, coast | 918 | Paracas Healers (health care, FADY_SHAMAN, Kallawaya, Ancient Medicine) |
| Igbo | African | NOK | Metal Casting (25) | Copper Ore | 918 | Igbo-Ukwu Bronzecasters (trade, ZENU_GOLDSMITHS, Nok Merchants, Metal Casting; cost 270 -> 130, hurry 216 -> 104, trade 75 -> 36) |
| Kuba | African | KONGOLESE | Ornamentation (27) | Prime Timber | 1008 | Kuba Mask Dancers (entertainer, SABAR_DRUMMER, same, Heraldry) |
| Baganda (BUGANDA) | African | KITARAN | Monarchy (31) | Banana, coast | 1200 | Buganda War Canoe (ship, HAIDA_WAR_CANOE, same, Boat Building; 95 -> 65) |
| Mossi | African | HAUSA | Horse Breeding (34) | Horse, grassland / plains | 1350 | Mossi Cavalry (mounted, SAVANNA_CAVALRY, same, Stirrup) |
| Elamite | Middle Eastern | AKKADIAN | Ideograms (20) | Barley | 708 | Elamite Archers (archer, MATNU, same, Bronze Working) |
| Urartian | Middle Eastern | HURRIANS | Canal Systems (37) | Copper Ore | 1512 | Urartian Horsemen (mounted, KUSHAN_RIDER, same, Horse Breeding) |
| Sogdian | Middle Eastern | SASSANIAN | Linguistics (31) | Silk | 1200 | Sogdian Caravan (trade, MYRH_CARAVAN, same, Trade) |
| Ryukyuan | Asian | JAPANESE | Compass (49) | Fish, coast | 2280 | Ryukyuan Trade Ship (sea trade, TRADE_JUNK, same, Chemistry) |
| Tangut | Asian | KHITAN | Calligraphy (36) | Horse | 1458 | Tangut Iron Cavalry (mounted, UIGHUR_KNIGHT, same, Armored Cavalry) |
| Vijayanagara | Asian | CHOLA | Architecture (44) | Elephants | 1920 | Vijayanagara War Elephant (mounted, MAHOUT_LANCER, same, Armored Cavalry) |
| Ahom | Asian | BURMESE | Civil Service (42) | Rice, coast | 1800 | Ahom Paiks (melee, TIGERCLAW, same, Civil Service) |
| Nuragic | European | SICILIAN | Megalith Construction (18) | Stone | 624 | Nuragic Archers (archer, SOTAROAS, same, Bronze Working) |
| Mycenaean | European | MINOAN | Chariotry (23) | Olives | 834 | Mycenaean Chariot (mounted, HITTITES_HITTITE_CHARIOT, same, Chariotry) |
| Frisian | European | BATAVIAN | Currency (33) | Cow, coast | 1296 | Terp Builders (worker, RIVER_WORKER, same, Plough) |

Every wonder: +1 culture, one copy of its culture resource; the resource enables the unit. Regions: Oceanian 3, North
American 4, South American 3, African 4, Middle Eastern 3, Asian 4, European 3. Unit roles: melee 2, law 1, gun 1,
archer 2, mounted 5, ship 3, trade 4 (one at sea), worker 2, entertainer 2, hunter 1, healer 1.

Choice of peoples (from the facts file's list): Majapahit and Shawnee (required). The others were picked for spread and
because a well-documented culture stands behind each. Dropped on purpose: Shona (live MUTAPA and ZIMBABWEAN cover Great
Zimbabwe), Goguryeo / Silla (live THREE_KINGDOMS / KOREAN / JOSEON), Charrua (too close to the live QUERANDI bola
hunters), Teotihuacan (a live wonder), Yoruba (a live religion), Wolof (live SENEGALI), Novgorod (live RUSSIAN).
Central American peoples (Lenca, Guna) would belong to the NORTH_AMERICAN region in the mod's convention (MAYAN,
PANAMAN are North American) - not used.

## Decisions and deviations (please read)

1. **Names.** Live culture resources carry the bare people's name and their unit combat repeats the wonder's name
   ("Culture (Maori)" twice). Guide 1.3 forbids both clashes, so: unit combats are named "Culture Units (<people>)";
   four resources whose bare name is taken are "<people> Heritage": Majapahit and Shawnee (the pack civilizations'
   adjectives), Tiwanaku and Vijayanagara (live city names - the validator reports those as errors). The other 20
   resources carry the bare name as live ones do. If the coordinator prefers one style for all 24, it is one line in
   `gen_wc.py` / the table.
2. **No splash screens.** Live culture wonders have no movie (the mod's own `TestCode.checkBuildingWonderMovies`
   exempts SPECIALBUILDING_C2C_CULTURE), so `art_WC.tsv` asks for icons only; the validator's 24 "World Wonder without
   <MovieDefineTag>" warnings are expected.
3. **Lapita canoe art**: the clone UNIT_CATAMARAN's own model `Art/Units/unique/polynesian/catamaran/coracle.nif` is
   NOT in the art index (validator: "art file not found") - **the live Polynesian Catamaran probably shows no model**
   (a live defect, not touched). My canoe uses the live `ART_DEF_UNIT_OUTRIGGER` model instead.
4. **Ryukyuan Trade Ship** is a copy of UNIT_TRADE_JUNK (Chemistry, obsolete at Submarine Warfare) - review WC
   finding 4: the first clone (UNIT_ARABIAN_GALLIOT) went obsolete at Astrolabe, two columns after the wonder's Compass,
   so its resource would almost never have met a trainable unit. Checker B11: every unit's ObsoleteTech lies at least 8
   columns after its WONDER's tech (smallest window now Marajoara, 26 -> 42).
5. Unit technologies moved from the clone (cost scaled, strength kept): Stickball Players (Athletics), Raised-Field
   Farmers (Irrigation), Marajoara Potters (Pottery), Igbo-Ukwu Bronzecasters (Metal Casting), Buganda War Canoe (Boat
   Building). All others keep the clone's technology. When the cost is scaled, the generator scales by the same ratio
   what the unit gives back - the hurry-production action's ADAPT_BUILDING_AND_UNIT_COSTS constant and `iBaseTrade`
   (review WC finding 3; live caravans give back 0.63-0.90 of their cost). Checker B12: hurry <= 0.90 x cost.
   The unit help's last sentence is built from the resource's in-game name ("... Majapahit Heritage culture
   resource"; review finding 5, checker B13).
6. Art models reused from another live culture unit of the same role where it fits the people better: Bhayangkara Guard
   (Javanese Taruma Warrior), Paracas Healers (Andean Kallawaya), Igbo-Ukwu Bronzecasters (Nok Merchants), Lapita
   canoe (Outrigger).
7. Old games: the region buildings exist in every running game, so the 24 wonders become buildable at once in the
   player's game (by the AI too, first come first served) - harmless, no popup. Removing the batch later from a save
   that holds one of the new units needs tombstones (ENGINE_FACTS_R8_UNITS 3.2 trap 10), like any unit batch.
8. Optional item 5 of facts 3.9 (adding the new resources to shared culture buildings such as BUILDING_DANCE_HAKA by
   merge entries) was NOT done: those buildings name specific dances of specific peoples.

## Validator (first run, 2026-11-14; superseded - after the review: 0 errors)

* 48 errors `BONUS_HZ_<X> missing <TechReveal>` / `missing <TechCityTrade>`: the validator treats every staged bonus as a
  manufactured one (`hz_validate.py` 890-892). WRONG in this first note: 191 live culture resources carry both tags
  as NONE (review finding 2) - now emitted, the errors are gone.
* WARN `Horizons_WC_CIV4UnitCombatInfos.xml: file name does not match any known kind; the game will not load it` - the
  game does load it (engine read above); the tool has no UnitCombatInfo kind (ENGINE_FACTS_R8_UNITS 3.1 says so), and
  the 24 "text key is not referenced" warnings for `TXT_KEY_UNITCOMBAT_HZ_CULTURE_*` follow from that. **The install
  tool must copy this file** (coordinator / tools engineer).
* 24 WARN "World Wonder without <MovieDefineTag>": decision 2.

## Game tests needed (facts G-W8)

* One new culture in a test game: buildable only in a city with C_AC_ + C_L_ of its region and the resource in radius;
  the resource appears; the unit is trainable; the unit shows its "Culture Units (...)" sub-combat; AI builds wonders
  over 100 turns.
* The unit combat file loads (count of UnitCombatInfos rises by 24; no XML error in the logs).
* The new resources show glyph 145 in the resource bar and the foreign advisor (Pedia lists them under C2C cultures).

## Sources (every fact in the texts)

Wikipedia articles were read on 2026-11-14 through WebFetch; museum pages through search results.

* Majapahit: https://en.wikipedia.org/wiki/Majapahit (Raden Wijaya crowned 10 Nov 1293; Trowulan; Hayam Wuruk 1350-1389;
  Gajah Mada, Palapa oath; Desawarnana / Nagarakretagama 1365 by Mpu Prapanca; end 1527, Demak; Bhayangkara palace guard
  in the Kuti rebellion 1319). The police name Bhayangkara: general knowledge (Indonesia's police day "Hari
  Bhayangkara"); verified by the reviewer (REVIEW_WC finding 9): Indonesian National Police page "The 79th Bhayangkara
  Day: a look back at the Indonesian National Police's origins" (inp.polri.go.id) and kontan.co.id ("Bhayangkara
  merupakan nama pasukan elite Majapahit pimpinan Gajah Mada"); Police Day "Hari Bhayangkara", 1 July. The Kuti
  rebellion of 1319: Britannica (Kuti, Jayanagara); Wikipedia "Gajah Mada"'s 1321 is the outlier.
* Bugis: https://en.wikipedia.org/wiki/Bugis (homeland Lake Tempe / Sidenreng; about six million; Lontara; La Galigo;
  migration in search of riches, prestige and influence; communities in Malaysia, Singapore).
  https://en.wikipedia.org/wiki/Padewakang (20-50 tons, tripod masts, mat sails, two quarter rudders; trepang voyages to
  northern Australia, Marege, late 16th - early 20th century; palari hull; pinisi-palari fleet the largest commercial
  sailing fleet by the early 1970s).
* Lapita: https://en.wikipedia.org/wiki/Lapita_culture (1600-500 BCE; dentate stamp; type site Foue peninsula, New
  Caledonia, Gifford and Shutler 1952; Fiji and western Polynesia about 1000 BCE, Tonga 900 BCE; obsidian trade; outrigger
  boats; ancestors of the Polynesians).
* Shawnee: https://en.wikipedia.org/wiki/Shawnee (Algonquian; homeland likely southern Ohio; towns Pennsylvania to
  Illinois and Georgia; Shawnee a lingua franca of trade; Blue Jacket; Tecumseh, Tenskwatawa; three federally recognized
  tribes in Oklahoma). https://en.wikipedia.org/wiki/St._Clair%27s_defeat (4 Nov 1791, near Fort Recovery; Little Turtle,
  Blue Jacket, Buckongahelas; largest Native victory).
* Muscogee: https://en.wikipedia.org/wiki/Muscogee (Mississippian descent; town with plaza, ball ground, square dance
  ground; Creek Confederacy; removal in the 1830s). https://en.wikipedia.org/wiki/Muscogee_(Creek)_Nation (Okmulgee;
  100,000 citizens in 2023; three federally recognized tribal towns).
  https://en.wikipedia.org/wiki/Indigenous_North_American_stickball (peoples; hickory sticks with netting; disputes
  settled by games; ball dance, rites, feast; tournaments today).
* Tlingit: https://en.wikipedia.org/wiki/Tlingit (rainforest of Southeast Alaska, Alexander Archipelago; Raven and Eagle;
  cedar clan houses with poles; Central Council). https://en.wikipedia.org/wiki/Chilkat_weaving (mountain goat wool,
  yellow cedar bark; one of the most complex techniques; a robe can take a year).
  https://en.wikipedia.org/wiki/Battle_of_Sitka (1-4 October 1804, Kiks.adi). Armour: Princeton University Art Museum
  object 37436 (helmets as crest animals or scowling faces, body armour of lashed wooden slats), American Museum of
  Natural History Northwest Coast Hall (slat armour of hide, wood, sinew; Tommy Joseph), Peter the Great Museum
  St. Petersburg (largest collection), Springfield Science Museum helmet carved from one piece of wood (search results).
* Mi'kmaq: https://en.wikipedia.org/wiki/Mi%27kmaq (Mi'kma'ki; seven districts; Grand Council; moose the most important
  game, seals, fish, shellfish; Membertou baptized 24 June 1610; Peace and Friendship Treaties 1725-1779; Marshall
  decision 17 Sep 1999).
* Tiwanaku: https://en.wikipedia.org/wiki/Tiwanaku (growth about 375-700, height 500-600, collapse about 1000-1050; 4 km2,
  10,000-20,000 people; Akapana, Kalasasaya, Gateway of the Sun; Kolata and Rivera from 1978; camelid caravans; UNESCO
  2000). https://en.wikipedia.org/wiki/Raised_field (waru waru; ditches; frost). Ortloff and Kolata, Water 15(21) 3845,
  2023 (raised beds against freezing); Christian Science Monitor 1991-10-09 (rebuilt fields farmed again).
* Marajoara: https://en.wikipedia.org/wiki/Marajoara_culture (400-1400; mounds for houses, cemeteries, defence, floods;
  Os Camutins 40 mounds, about 10,000; island up to 100,000; red / black on white; urucum, kaolin, jenipapo, charcoal,
  soot; urns closed by bowls; Meggers and Evans 1950s; Roosevelt 1980s; Teso dos Bichos abraders).
* Paracas: https://en.wikipedia.org/wiki/Paracas_culture (800-100 BCE, Ica Region; Tello 1920s; Wari Kayan on Cerro
  Colorado; backstrap looms, embroidered mantles, dyes from many regions; trepanation for fractures; Nazca from Paracas).
* Igbo: https://en.wikipedia.org/wiki/Igbo-Ukwu (Isaiah Anozie 1938; Thurstan Shaw 1959; 9th century, about 850;
  lost-wax; five pieces in the British Museum; capital of Nri from the 8th or 9th century).
  https://en.wikipedia.org/wiki/Mmanwu (masquerade, ancestors, festivals).
* Kuba: https://en.wikipedia.org/wiki/Kuba_Kingdom and https://en.wikipedia.org/wiki/Kuba_people (Sankuru, Lulua, Kasai;
  Shyaam a-Mbul a Ngoong about 1625; nyim of the Bushoong; nineteen groups; kingdom exists; ndop after 1700 by Misha
  mi-Shyaang a-Mbul; helmet masks). https://en.wikipedia.org/wiki/Kuba_textiles (men weave, women embroider; cut-pile).
  Masks: Liverpool Museums "Royal mask, Ngady aMwaash"; Harvard Peabody "Ngaady a Mwaash Mask"; Detroit Institute of Arts
  (dances at initiations, funerals, royal gatherings); Hamill Gallery (Bwoom for the commoners).
* Buganda: https://en.wikipedia.org/wiki/Buganda (Nalubaale; bananas, matooke; barkcloth; war-canoe fleets from the 1840s,
  Mamba clan's head as admiral; Mutesa I: 66 wars in 28 years, 230 canoes against the Sesse Islanders; abolished 1967,
  restored 1993, Muwenda Mutebi II 36th Kabaka).
* Mossi: https://en.wikipedia.org/wiki/Mossi_Kingdoms (Yennenga and Ouedraogo; Ouagadougou, Yatenga; Mogho Naaba; cavalry
  raids into Mali; Songhai holy war 1497; French 1896; kingdoms survive). Corrected by review finding 1: the sack of
  Timbuktu is fourteenth-century (Tarikh al-Sudan; 1337 or about 1343), Walata 1480 (africanhistoryextra.com "The Mossi
  States"; "A history of the south-western Saharan towns") - Wikipedia lumps both into the 15th century.
* Elam: https://en.wikipedia.org/wiki/Elam (3200-539 BCE; Proto-Elamite undeciphered; Linear Elamite; Chogha Zanbil about
  1250 BCE, Untash-Napirisha). https://en.wikipedia.org/wiki/Battle_of_Ulai (about 653 BCE, Teumman; relief in the British
  Museum; Susa sacked 647 BCE). Archers: Til-Tuba relief captions (Bible Land Pictures 37558/37563: "the Elamites are
  mostly archers") and an academic abstract on Elamite military strength (archers, composite bow; academia.edu 19658110).
* Urartu: https://en.wikipedia.org/wiki/Urartu (860-590 BCE; Tushpa on Lake Van; canals under Menua and Argishti I, some
  still used; Erebuni 782 BCE; horses found by Tiglath-Pileser III when he defeated Sarduri II - 743 BCE per the
  Wikipedia articles "Sarduri II" and "Battle of Kummuh" (745 is his accession year; review finding 6); lost-wax bronze helmets, weapons,
  cauldrons; fortresses; Medes took Van 590 BCE).
* Sogdia: https://en.wikipedia.org/wiki/Sogdia (Amu Darya / Syr Darya; Zeravshan; Samarkand, Bukhara; Silk Road
  middlemen; lingua franca; 313 CE letter in a Gansu watchtower about Luoyang; Afrasiab murals 648-651, Varkhuman).
* Ryukyu: https://en.wikipedia.org/wiki/Ryukyu_Kingdom (1429, Sho Hashi, Shuri; tributary of Ming; partners incl.
  Ayutthaya, Malacca; Rekidai Hoan 150 voyages 1424-1630s; ships often supplied by Ming; Satsuma 1609; Okinawa
  Prefecture 1879; Naha "the major port", Sho Hashi "constructed Naha harbor" - verified by the reviewer, finding 9).
* Tangut: https://en.wikipedia.org/wiki/Western_Xia (1038-1227; Li Yuanhao; Xingqing / Yinchuan; script 1036, Yeli Renrong;
  Iron Cavalry of 3,000; Iron Hawk cavalry 1082; Tangut Tripitaka; 1189 printing of 100,000 copies; Mongols 1227).
* Vijayanagara: https://en.wikipedia.org/wiki/Vijayanagara_Empire (1336, Harihara I and Bukka Raya I; Krishnadevaraya
  1509-1529; Talikota 23 Jan 1565; to 1646; Paes, Nunes; elephants). https://en.wikipedia.org/wiki/Hampi (UNESCO 1986;
  second-largest city by 1500; elephant stables with eleven domed chambers).
* Ahom: https://en.wikipedia.org/wiki/Ahom_kingdom (1228 Sukaphaa; Yandabo 1826; wet rice and embankments; Buranjis,
  kaghazi raj; paik system: three months a year, four paiks a got, Bora 20 ... Phukan 6,000, escapes from service).
  https://en.wikipedia.org/wiki/Battle_of_Saraighat (March 1671; Lachit Borphukan; naval).
* Nuragic: https://en.wikipedia.org/wiki/Nuragic_civilization (from about 1800 BCE; over 7,000 nuraghi; Su Nuraxi UNESCO
  1997; bronzetti up to 39 cm incl. warriors, archers, animals, ships; copper and lead; Mont'e Prama 1974, about 2.5 m;
  Rome 238 BCE; survival in the interior).
* Mycenaean: https://en.wikipedia.org/wiki/Mycenaean_Greece (1750-1050 BCE; Lion Gate; Linear B deciphered 1952; Pylos
  burnt about 1180 BCE, tablets baked; olive oil export; Pylos chariot fresco about 1350 BCE; Dendra panoply about 1400 BCE;
  collapse). Chariot tablets: A. Evans, The Palace of Minos / Scripta Minoa II (1952), "Chariot tablets" of the Room of
  the Chariot Tablets, Heidelberg digital edition (evans1952).
* Frisians: https://en.wikipedia.org/wiki/Frisians (Friesland, East and North Frisia; Mare Frisicum; Dorestad "Frisian"
  = merchant; Radbod d. 719; West Frisian official, about 350,000 native speakers).
  https://en.wikipedia.org/wiki/Terp (from about 500 BCE; up to 15 m; 1,200 in Groningen and Friesland; dikes about 1200;
  soil dug away in the 18th-19th centuries).

No quotations are used in this batch.

## Review (r8-rev-world, REVIEW_WC.md, 2026-11-15): ACCEPTED WITH FIXES - all six applied

1 Mossi pedia: Timbuktu fourteenth century, Walata 1480. 2 TechReveal / TechCityTrade NONE on the 24 resources.
3 hurry constant and iBaseTrade scaled with a rescaled cost (Igbo 104 / 36, Marajoara 65 / 45), checker B12.
4 Ryukyuan Trade Ship now a copy of UNIT_TRADE_JUNK, checker B11. 5 helps name "X Heritage", checker B13.
6 Urartian pedia 743 BCE. Sources of finding 9 added above.
