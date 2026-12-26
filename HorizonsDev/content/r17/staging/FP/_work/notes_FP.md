# Batch FP - round 17 "Mosaic", Prehistoric (author r17-a1, 2026-12-19)

35 plan technologies (`research\thin_techs_r17.tsv`, batch FP), need 42; staged 42: 29 ordinary, 3 National
Wonders, 10 World Wonders (13 wonders = 31 of 100). Generator `_work\gen_fp.py` (one table) + writer `_work\emit_fp.py`;
own checks `_work\verify_fp.py`; sources `_work\src\*.txt` (Wikipedia plain-text extracts, first line = URL; fetched by
`_work\fetch.py`, a few at a time with back-off). Tech Civilopedia texts dumped by `_work\techpedia.py`.

## 1. The list (plan tech, live column, Type, name, kind, gate, effect, price = house)

| tech | col | Type (BUILDING_) | name | kind | iCost | gate | effect |
|---|---|---|---|---|---|---|---|
| LANGUAGE | 1 | HZ_GOSSIP_CIRCLE | Gossip Circle | REG | 10 | - | +1 culture, education 1 |
| LANGUAGE | 1 | HZ_KEBARA_CAVE | Kebara Cave | WW | 60 | - | +1 research, +2 culture, education 3 |
| DECEPTION | 3 | HZ_HUNTING_BLIND | Hunting Blind | REG | 20 | - | +1 food, +1 espionage |
| HERBALISM | 3 | HZ_HERB_LORE_HUT | Herb Lore Hut | REG | 20 | - | +1 health, education 1 |
| TRAILS | 3 | HZ_SWEET_TRACK | Sweet Track | WW | 120 | marsh in vicinity (PrereqOrTerrain) | +1 trade route, +1 food, +1 prod, +2 gold, +1 culture |
| COOPERATION | 4 | HZ_COMMUNAL_HEARTH | Communal Hearth | REG | 25 | - | +1 food, +1 culture |
| HARD_HAMMER_PERCUSSION | 4 | HZ_HAMMERSTONE_QUARRY | Hammerstone Quarry | REG | 25 | - | +1 prod, +10 pct prod with Stone, education 1 |
| PERSISTENCE_HUNTING | 4 | HZ_RUNNERS_CAMP | Runners' Camp | REG | 25 | - | +1 food, hunter XP 2, recon XP 1, education 1 |
| SHELTER_BUILDING | 4 | HZ_WINDBREAK | Windbreak | REG | 25 | - | +1 health, food kept 10, defence 5 |
| CULTURAL_IDENTITY | 6 | HZ_GROTTE_DES_PIGEONS | Grotte des Pigeons | WW | 210 | hill or peak in vicinity | +5 culture, +1 gold, +2 happy, Great Artist 2, tourism 2 |
| PIERCING | 6 | HZ_BONE_POINT_CARVER | Bone Point Carver | REG | 35 | - | +1 prod, +1 culture, hunter XP 2 |
| SCRAPING | 6 | HZ_SHAFT_SCRAPERS_BENCH | Shaft Scraper's Bench | REG | 35 | - | +1 prod, +1 gold, throwing/archer prod 10 |
| BARK_WORKING | 7 | HZ_BARKCLOTH_BEATER | Barkcloth Beater | REG | 40 | - | +1 happy, +1 prod, +1 culture |
| POISON_CRAFTING | 7 | HZ_BORDER_CAVE | Border Cave | WW | 240 | - | +2 food, +2 health, +2 research, +3 culture, hunter/archer/thrower XP 2, Great Hunter 2 |
| FLINT_KNAPPING | 8 | HZ_SPIENNES_FLINT_MINES | Flint Mines of Spiennes | WW | 270 | - | +6 prod, +3 gold, +25 pct prod with Flint, Great Engineer 2 |
| CONDUCT | 9 | HZ_PEACEMAKING_CIRCLE | Peacemaking Circle | REG | 50 | - | +1 happy, +1 culture, crime -5 |
| MICROLITH | 9 | HZ_SLOTTED_POINT_MAKER | Slotted Point Maker | REG | 50 | - | +1 food, +1 prod, +1 gold, hunter/archer prod 10 |
| MICROLITH | 9 | HZ_HOWIESONS_POORT | Howiesons Poort Shelter | WW | 300 | - | +3 prod, +4 research, +2 culture, +1 happy, archer/thrower prod 15, Great Hunter 2 |
| THEFT | 9 | HZ_HIDDEN_CACHE | Hidden Cache | REG | 50 | - | +3 gold, espionage defence 10, crime -3 |
| AXE_MAKING | 10 | HZ_AXE_MAKERS_BENCH | Axe Maker's Bench | REG | 56 | - | +2 prod, +1 gold, melee prod 10 |
| PORTABLE_SHELTERS | 10 | HZ_TENT_MAKER | Tent Maker | REG | 56 | - | +1 health, +1 happy, +1 prod |
| SPEAR_MAKING | 10 | HZ_SPEAR_MAKER | Spear Maker | REG | 56 | - | +1 food, +2 prod, melee/hunter prod 10 |
| SPEAR_MAKING | 10 | HZ_KATHU_PAN | Kathu Pan | WW | 336 | - | +3 food, +3 prod, +1 research, +2 culture, +2 happy, melee/hunter XP 2, Great Hunter 2 |
| TATTOOS | 10 | HZ_INITIATION_LODGE | Initiation Lodge | REG | 56 | - | +1 happy, +2 culture, +1 XP for new units, education 1 (rev1) |
| HEAT_TREATMENT | 11 | HZ_STONE_ROASTING_PIT | Stone Roasting Pit | REG | 62 | - | +2 prod, +1 research, flammability 2 once |
| HEAT_TREATMENT | 11 | HZ_PINNACLE_POINT | Pinnacle Point | WW | 372 | coastal (bWater, iMinAreaSize 10) | +4 food, +2 prod, +2 research, +2 culture, +2 health, +2 happy, Great Scientist 1, education 3 |
| HZ_SIGNALING | 11 | HZ_HILLTOP_BEACON | Hilltop Beacon | REG | 62 | - | +1 happy, +1 espionage, defence 15, espionage defence 20, war weariness -10, recon XP 2 |
| SPEARFISHING | 11 | HZ_LEPENSKI_VIR | Lepenski Vir | WW | 372 | river (bRiver) | +4 food, +6 culture (doubles at 1000 turns), +1 gold, +2 happy, +1 health, Great Artist 3, tourism 3 |
| STONE_BUILDING | 11 | HZ_DRYSTONE_BUILDER | Drystone Builder | REG | 62 | - | +2 prod, +1 culture, defence 10 |
| ATLATL_MAKING | 12 | HZ_DART_RANGE | Dart Range | REG | 68 | - | +1 food, +1 prod, +1 happy, throwing XP 3, hunter XP 1 |
| SLASH_AND_BURN | 12 | HZ_SWIDDEN_FIELD | Swidden Field | REG | 68 | forest or jungle in vicinity (PrereqOrFeature) | +3 food, +1 prod, flammability 3 once |
| OBSIDIAN_WEAPONS | 13 | HZ_OBSIDIAN_WORKSHOP | Obsidian Workshop | REG | 74 | Obsidian (PrereqBonuses; TechCityTrade = Obsidian Weapons) | +2 prod, +2 gold, melee prod 15 |
| CHIEFDOM | 14 | HZ_CHIEFS_STOREHOUSE | Chief's Storehouse | REG | 80 | - | +2 food, +2 gold, +1 culture, food kept 15 |
| CHIEFDOM | 14 | HZ_ASSEMBLY_OF_CHIEFS | Assembly of Chiefs | NW | 160 | - | +2 prod, +2 gold, +4 culture, +2 happy, maintenance -10, war weariness -15, crime -10 (city only) |
| HZ_OUTRIGGER_CANOES | 14 | HZ_SENNIT_BRAIDER | Sennit Braider | REG | 80 | coastal (bWater) | +2 prod, +1 commerce, +2 gold, sea unit prod 10 |
| SLAVERY | 15 | HZ_RANSOM_HUT | Ransom Hut | REG | 86 | - | +3 gold, +2 espionage, +1 happy, war weariness -10 (rev1) |
| SLAVERY | 15 | HZ_HOSTAGE_EXCHANGE | Hostage Exchange | NW | 172 | - | +1 trade route, +3 gold, +2 culture, +3 espionage, +2 happy, espionage defence 25, war weariness -20 |
| WARFARE | 15 | HZ_WEAPON_STORE | Weapon Store | REG | 86 | - | +3 prod, defence 15, military prod 10, melee XP 2, melee/siege prod 15 (rev1) |
| FELINE_DOMESTICATION | 16 | HZ_SHILLOUROKAMBOS | Shillourokambos | WW | 552 | Storage Pit / Granary / Modern Granary (PrereqOrBuildings, whole chain) | +4 food, +2 prod, +3 gold, +3 research, +4 culture, +3 health, +3 happy, food kept 25, disease -5 |
| MYSTICISM | 17 | HZ_TRANCE_DANCE_CIRCLE | Trance Dance Circle | REG | 98 | - | +4 culture, +2 happy, Great Prophet 1 |
| MEGAFAUNA_DOMESTICATION | 18 | HZ_FODDER_STORE | Fodder Store | REG | 104 | - | +2 food, +2 prod, +1 health, mounted prod 10 |
| MEGAFAUNA_DOMESTICATION | 18 | HZ_BEAST_MASTERS_LODGE | Beast Masters' Lodge | NW | 208 | - | +1 food, +4 prod, +3 culture, +2 happy, mounted XP 3, mounted prod 25, Great Hunter 2 |

All 42 names were searched (round 16 tool, then `names_r17.py`) and CLAIMED for FP with `--mine FP`; `--batch FP`:
0 clashes. Renamed before claiming: "Message Stick Carver" (too near the live unit "Message Stick Carrier") -> Hilltop
Beacon; "Sail Mat Weaver" (live "Sail Weaver") -> Sennit Braider; "Herbalist's Hut" (live "Herbalist") -> Herb Lore
Hut; "Captives' Compound" (live Slave Compound system) -> Ransom Hut. Already in the game, so not used: Skara Brae,
Blombos Cave, Altamira, Lascaux, Gobekli Tepe, Catalhoyuk, Star Carr, Sungir, Shanidar, Olduvai, Schoningen, Dolni
Vestonice kilns, Wonderwerk, Sibudu, Cactus Hill, Meadowcroft, Blackwater Draw, Venus of Willendorf.

## 2. Numbers (decision 4)

- Prices: every iCost = the house price (`cost_r17.py check staging\FP`: 0 PRICE / WEAK lines). Ratings as the
  models: ordinary 1/1/1/1, iAsset 4, iConquestProb 75; NW iMaxPlayerInstances 1, bNeverCapture 1; WW
  iMaxGlobalInstances 1, 2/0/1/2, iAsset 10, iConquestProb 100, bNukeImmune 1, MovieDefineTag; iHurryCostModifier 100.
- Live neighbours printed with `cost_r17.py <all 35 techs>` (house ratio 1.00 for ordinary in every column 1-18).
  Scale anchors: Community Discussions 10 (col 1), Creation Myth / Fire Pit 20 (col 3), Basketmaker / Childcare Hut
  25 (col 4), Animal Snare Traps 35 (col 6), Bark Gatherer 40 (col 7), Boneworker 45 (col 8), Abatis / Dining Hall 50
  (col 9; NW Microlith Workshop 100), Beadworker / Bonfire 56 (col 10; NW Great Bonfire 112), Barter Post / Branding
  Hut 62 (col 11; WW Fine Stoneware Carvers 372), Carpenter / Fire Abatis 68 (col 12), Canoe Builder 74 (col 13),
  Chief's Hut / Boatyard 80 (col 14; NW Chief's Funeral Pyre 160), Fertility Festival NW 172 (col 15), Animal Trainers
  92 (col 16), Ger / Riding School 98 (col 17), Log Roller System NW 208, Gobekli Tepe WW 624 (col 18). Also printed
  with `HZ\content\r3\showb.py`: Stoneworker 25 (+1 prod), Hide Scraping Rack 35, Spearfisher 62, Signal Drums 62
  (defence 5, culture 3, espionage 3), Canoe House 80, Tattooer 56, Stick Combat 86, Catalhoyuk 588, Olduvai 210.
  Our ordinary buildings carry 1-2 yields (+ small XP / production modifiers) as those neighbours do.
- Value tool (`value_r17.py staging\FP`): 0 flagged, production share 0.55 (16 of 29 ordinary; every workplace -
  quarry, carver, bench, beater, maker, pit, builder, field, workshop, braider, store - carries hammers, decision
  4.5; Barkcloth Beater and Tent Maker had their gold swapped for a hammer for that reason). Tuned on the way:
  Gossip Circle (crime part dropped, was ABOVE-P75), Kebara (happiness dropped, ABOVE-1.6), Herb Lore Hut (disease -2
  dropped: the model values disease reduction very high at Prehistoric, was 202 per 1,000), Grotte (+1 culture),
  Spiennes (+1 prod +1 gold), Slotted Point (+1 gold), Pinnacle (+1 happy), Hilltop Beacon (+1 espionage), Sennit
  (+1 gold), Weapon Store (+1 prod); Border Cave +1 culture and Shillourokambos +1 research for round 14's WEAK bar.
- No empire-wide effect anywhere (no Global* tag, no FreeBuilding, no player-wide tag); every effect is the city's.
  The three National Wonders' modifiers (maintenance, war weariness, espionage defence, mounted production) are
  city-local. No free population.
- Resource gate: 1 of 42 (Obsidian Workshop; Obsidian trades at Obsidian Weapons, its own column). Water / terrain
  gates only where the subject needs them: Sweet Track (marsh), Grotte (hills), Pinnacle Point (coast), Lepenski Vir
  (river), Sennit Braider (coast), Swidden Field (forest / jungle). No religion / corporation / civic gate.
- Shillourokambos gate: PrereqOrBuildings lists the whole storage chain Storage Pit / Granary / Modern Granary.

## 3. Life (decision 4.7)

- Ordinary buildings: ObsoleteTech TECH_CITY_PLANNING (live column 38; 20+ columns after every FP column),
  ObsoletesToBuilding BUILDING_ANCIENT_CUSTOMS - the same retirement the live Prehistoric neighbours (Stoneworker,
  Hide Scraping Rack, Awl Maker's Hearth, Stick Combat) use. Columns 1-11 also list ReplacementBuildings Ancient
  Customs (as the neighbours); from column 12 on Ancient Customs itself arrives fewer than 12 columns later, so those
  ten buildings keep the obsolete step but no ReplacementBuildings (the value tool counts a replacement as the end of
  life).
- What each stands beside: Gossip Circle beside Community Discussions; Hunting Blind beside Animal Snare Traps;
  Herb Lore Hut beside Belladonna / the herbal line; Communal Hearth beside Fire Pit; Hammerstone Quarry beside
  Stoneworker; Runners' Camp beside the hunter camps; Windbreak beside Cave Shelter; Bone Point Carver beside
  Boneworker; Shaft Scraper's Bench beside Hide Scraping Rack; Barkcloth Beater beside Bark Gatherer; Peacemaking
  Circle beside Executioner / Dining Hall; Slotted Point Maker beside the Microlith Workshop NW; Hidden Cache beside
  Abatis; Axe Maker's Bench, Spear Maker and Weapon Store beside Stick Combat and the weapon huts; Tent Maker beside
  Ger; Initiation Lodge beside Tattooer; Stone Roasting Pit beside Flint Knapper; Hilltop Beacon beside Signal Drums
  (different parts: defence / espionage defence / war weariness / recon XP against Signal Drums' culture and
  espionage); Drystone Builder beside Carpenter; Dart Range beside the throwing line; Swidden Field beside Carpenter /
  Fire Abatis; Obsidian Workshop beside Canoe Builder; Chief's Storehouse beside Chief's Hut (civic-gated, ours is
  not); Sennit Braider beside Canoe House; Ransom Hut beside the camps; Trance Dance Circle beside Divine Monument;
  Fodder Store beside Riding School. All retire into Ancient Customs at City Planning.
- Wonders (10 WW, 3 NW): never obsolete.

## 4. World Wonders - real, dated, in era (sources in `_work\src`)

| wonder | date | source file |
|---|---|---|
| Kebara Cave | Neanderthal use 60,000-48,000 BP; Kebara 2 ~60,000 BP | Kebara_Cave.txt |
| Sweet Track | built 3807/3806 BC (dendro) | Sweet_Track.txt |
| Grotte des Pigeons (Taforalt) | shell beads 85,000-82,000; cemetery 15,100-14,000 | Taforalt.txt |
| Border Cave | 250,000 years of layers; organic tools 44,000-42,000 BP | Border_Cave.txt |
| Flint Mines of Spiennes | 4300-2200 BC | Neolithic_flint_mines_of_Spiennes.txt |
| Howiesons Poort Shelter | industry ~65,000-60,000 (OSL); found 1927 | Howiesons_Poort.txt |
| Kathu Pan | points ~500,000 BP | Kathu_Pan.txt |
| Pinnacle Point | 170,000-40,000 | Pinnacle_Point.txt |
| Lepenski Vir | 9500/7200-5500 BC; trapezoid phase 6300-6000 BC | Lepenski_Vir.txt |
| Shillourokambos | late 9th to 8th millennium BC; cat grave ~9,500 years | Shillourokambos.txt |

Era fit: Palaeolithic sites on the early columns; the three Neolithic ones (Sweet Track, Spiennes, Shillourokambos)
are on Trails / Flint Knapping / Feline Domestication, where the subject (plank trackway, flint mining, first cat)
is the technology itself; their dates are later than the column's game era would suggest - see doubts.

## 5. Sources per ordinary text (fact -> file)

Gossip Circle: Dunbar 1996, vocal grooming, criticism -> Grooming,_Gossip,_and_the_Evolution_of_Language.txt.
Hunting Blind: stubble blind in two to three minutes, cabins -> Hunting_blind.txt; Lovelock decoys (1924, eleven,
tule, AMS 300 / 130 BC) -> Lovelock_Cave.txt.
Herb Lore Hut: 60,000 years, Sumerian lists 5,000+ years, Ebers 1550 BC 700 remedies -> Herbal_medicine.txt; El
Sidron 49,000 years -> El_Sidron.txt; yarrow / camomile at El Sidron (flavour or medicine), Shanidar pollen and the
rodent doubt -> Neanderthal.txt. (A poplar / Penicillium claim was dropped: not in any fetched page.)
Hammerstone Quarry -> Hammerstone.txt. Runners' Camp -> Persistence_hunting.txt. Windbreak -> Terra_Amata_
(archaeological_site).txt (de Lumley 1966, 380,000 BC walls against the mistral; Villa's critique, ~230,000).
Bone Point Carver -> Bone_tool.txt. Shaft Scraper's Bench -> Scraper_(archaeology).txt. Barkcloth Beater ->
Barkcloth.txt. Hidden Cache -> Cache_(archaeology).txt (redirects to Hoard). Axe Maker's Bench -> Hand_axe.txt.
Tent Maker -> Tipi.txt. Spear Maker -> Spear.txt. Initiation Lodge -> Rite_of_passage.txt (van Gennep 1909) +
Taforalt.txt (tooth avulsion). Hilltop Beacon -> Beacon.txt. Drystone Builder -> Dry_stone.txt. Dart Range ->
Spear-thrower.txt. Swidden Field -> Slash-and-burn.txt. Obsidian Workshop -> Obsidian.txt. Chief's Storehouse and
Assembly of Chiefs -> Chiefdom.txt (Service, Earle, Carneiro). Ransom Hut -> Ransom.txt. Hostage Exchange ->
Hostage.txt. Weapon Store -> Prehistoric_warfare.txt (Kelly, Jebel Sahaba 24 of 59, Nataruk, Iberian archer art,
palisades). Communal Hearth -> Hearth.txt + Food_sharing.txt. Peacemaking Circle -> Talking_stick.txt. Slotted Point
Maker -> Microlith.txt. Stone Roasting Pit -> Silcrete.txt (Pinnacle Point 60,000-80,000, maybe 164,000; Europe
25,000). Sennit Braider -> Sennit.txt (Gibbings 1946). Trance Dance Circle -> San_religion.txt. Fodder Store ->
Fodder.txt + War_elephant.txt (3-5 tonnes). Beast Masters' Lodge -> Megafauna.txt (Wallace 1876, 80 of 100 over a
tonne) + Reindeer.txt + War_elephant.txt (mahout, India by the 6th century BC, Gaugamela, Hydaspes).
Wonder texts were checked sentence by sentence against their files at the end; removed as unsourced: Kebara "long
debate" (now "speculation"), Howiesons "two amateurs" / "mountain pass" / "not common again for tens of thousands of
years" (now the source's "anticipate styles that do not appear again until far later"), Border Cave "high on the
western face" / "stick for spreading poison on arrows" (now "applicator of poison" as d'Errico), Shillourokambos
"published" (now "excavated") and the mice sentence.
Ransom / hostage texts say plainly that the written record is historic and how far back the customs go is unknown.

## 6. Status of texts

All 42 Civilopedia texts are written from the fetched pages (90-160 words, validator R11-WORDS clean); no text is
pending. Checks at hand-back: validator `ERRORS: 0  WARNINGS: 0`; value tool `VALUE: 42 buildings, 0 flagged,
production share 0.55`; cost check 0 PRICE / WEAK; names `--batch FP` 0 clashes; `verify_fp.py` PASS.

## 7. Art

`_work\art_FP.tsv`: 42 icon rows + 10 splash rows; silhouettes differ (cave mouths are each given a distinct
foreground object: hyoid bone, shell beads, notched stick, segment blade, stone point, sea caves).
Art defines staged: `Modules\Horizons\Horizons_FP_CIV4ArtDefines_Building.xml` (ST form, button
`Art/Interface/Buttons/Horizons/hz_<name>.dds`).

## 8. Doubts / for the coordinator

- Era fit of three Neolithic wonders on Prehistoric columns: Sweet Track (3807 BC) on Trails (col 3), Spiennes
  (4300-2200 BC) on Flint Knapping (col 8), Shillourokambos (8th millennium BC) on Feline Domestication (col 16).
  Each is the defining real example of its technology and all Palaeolithic anchors of those subjects are already in
  the game or unsourced; the reviewer may judge decision 4.3 ("date in the technology's era") differently.
- Ransom Hut / Hostage Exchange on Slavery: the customs are attested only in written history; both texts say so.
  They avoid the live Worldview slavery system (no slave mechanics). Museum tone kept.
- Beast Masters' Lodge (NW) on Megafauna Domestication: the game technology is a fiction (ridden megafauna); the
  text says plainly that no mammoth taming is known and points to elephants and reindeer.
- Windbreak rests on Terra Amata, whose stone walls are disputed (Villa); the text gives both views.
- The value model prices disease reduction very high at Prehistoric (Herb Lore Hut disease -2 alone = 2.9 per turn),
  so the herb hut carries +1 health instead of a disease line.
- Art: Kebara, Grotte des Pigeons, Border Cave, Howiesons Poort and Pinnacle Point are all caves / shelters; their
  icon briefs put a different object in front (hyoid bone, shell beads, notched stick, hafted segment, sea caves +
  mussel) so the silhouettes differ; painters may still want a second look.

## 9. Reviewer

Reviewed by r17-rev1 on 2026-12-19: see `review_FP.md` (three items re-balanced, five texts corrected, eight icon briefs).
