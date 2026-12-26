# Batch TR (round 7 "Tapestry") - 17 new map resources and 22 buildings that use them

Everything is written by `_work\gen_tr.py` from ONE table, `_work\tr_table.py` (a separate module so that the
checker can import the same table; no number or text lives anywhere else). `python _work\gen_tr.py` rewrites all
staged files; `python _work\verify_tr.py` checks them against the live game (read-only) and the table.
Nothing outside `staging\TR` was written; the game was not started. The first, interrupted attempt had left only
`_work\sim\census.py` (+ its table); it was sound and is kept (`census_size3.tsv` re-run for 6 seeds).

## Decisions taken as briefed

* Land resources `BONUSCLASS_MISC`, sea `BONUSCLASS_SEAFOOD`, all `iPlacementOrder` 9, `iConstAppearance` 100,
  rands 25 x 4, no `bNormalize`, `MapCategoryTypes` = `MAPCATEGORY_EARTH` only, climate by terrain / feature rules
  on land (no `iMaxLatitude` on land; ginseng has `iMinLatitude 5`, harmless on other scripts - T2). Sea resources
  list COAST + COAST_POLAR + COAST_TROPICAL (+ LAKE_SHORE / LAKE) - T8; latitude is used only at sea.
* Glyphs: the 17 free cells 233-249, one each (`glyphs_TR.tsv`: index, character 8900 + index, what it shows).
  The two core font textures still have to be patched with `bonus_probe\font_patch.py` (coordinator, T9).
* Improvement hookup: 13 merge entries (`Horizons_TR_CIV4ImprovementInfos.xml`), one per improvement of every chain
  used, holding only `Type`, `BonusTypeStructs` (new resources only, `bBonusMakesValid` 1, `bBonusTrade` 1, yields;
  no `iDiscoverRand`, no `iDepletionRand`) and, for PLANTATION, MINE, SHAFT_MINE, MODERN_MINE, CORE_MINE and QUARRY,
  the live `PropertyManipulators` block copied byte for byte out of `Assets\XML\Terrain\CIV4ImprovementInfos.xml`
  by the generator (the checker compares the bytes). Chains:
  plants = PLANT_GATHERING_CAMP > PLANT_PICKING_CAMP > PLANTATION > VERTICAL_FARM;
  lapis, opals, malachite, mica = STONE_TOOLS_WORKSHOP > MINE > SHAFT_MINE > MODERN_MINE > CORE_MINE (no peaks: `bPeaks` 0,
  so the mountain-mine chain is not needed); alabaster = EARLY_QUARRY > QUARRY > CORE_MINE; nitre and guano =
  SALT_GATHERER > QUARRY > CORE_MINE; sea = FISHING_BOATS. The alternative upgrades of the live entries
  (picking camp -> lumberjack / silk farm, stone tools workshop -> early quarry) are not hooked: on our resources the
  engine refuses those upgrades, the main chain still works.
* Every building needs only `RawVicinityBonus` (the resource inside the city radius), so all of them work even if
  the merge entries fail test G5. Two use the live provider pattern (`ExtraFreeBonuses`), named here as required:
  Attar Distillery -> BONUS_PERFUME (the live Perfume Maker pattern: a raw local material made into a trade good);
  Guano Depot -> BONUS_FERTILIZERS (the live Fertilizer Plant pattern - guano WAS the first commercial fertilizer).
  The two wonders also grant goods to trade away: Sar-i Sang 2 x BONUS_HZ_LAPIS_LAZULI (the live
  BUILDING_RESOURCES_SALT pattern of a building granting a MAP resource: the ancient world's single lapis source
  exporting its surplus) and Chincha 2 x BONUS_FERTILIZERS.
* Health / happiness on the bonus itself: 8 of 17 (ginseng +1 health, oysters +1 health, sturgeon +1 health;
  sandalwood, lapis, opals, red coral +1 happiness; betel -1 health / +1 happiness like the live drugs).
* Costs: house table at the technology's cost column (TECH_HZ_* from TECH_PLAN_R7.tsv, live techs from
  cost_columns.tsv), ordinary x1, World Wonder x6; the generator computes, the checker and hz_validate re-check.

## Collisions found and replacements (names_existing_r7.tsv + grep of Assets\XML and Assets\Modules)

| starting subject | found | decision |
|---|---|---|
| Gum Arabic | `BUILDING_GROVE_ACACIA` "Grove (Acacia)" - an acacia grove that needs BONUS_RESIN | replaced by **Betel** (spare) |
| Kola Nuts | `BUILDING_GROVE_COLA` "Grove (Cola)", pedia about the kola nut | replaced by **Yerba Mate** (spare) |
| Maple (sugar maple) | `BUILDING_GROVE_MAPLE` "Grove (Maple)", pedia about maple syrup | replaced by **Mica** (spare) |
| Saltpeter | display name "Saltpeter" is taken by the map sign of the BtS saltpeter event (TXT_KEY_SIGN_EVENT_SALTPETER_1; hz_validate error) - no resource or building has the subject | kept the subject, named **Nitre** (`BONUS_HZ_NITRE`; the mineral name of natural potassium nitrate; the pedia says "Nitre, or saltpeter") |
| Lapis Lazuli | `BONUS_LAZULITE_ORE` / "Mine (Lazulite)" exist - lazulite is a different, phosphate mineral | kept; the pedia says they differ |
| Red Coral | FEATURE_CORAL_REEF, "Presence of Coral" (reef habitat) | kept: precious Corallium is a different subject (jewellery, not reef); the pedia says so |
| Oysters | BONUS_PEARLS (pearl oysters), "Farm - Crop (Oyster Mushroom)" | kept: edible oyster beds are a distinct subject |
| spares Jet, Abalone | "Mine (Jet)", "Abalone Diggers" exist | not used |
| spare Mastic | BONUS_RESIN / Grove (Resin) cover tree resins | not used |
Clean: ginseng, sandalwood, cinchona, camphor, cork oak, opals, guano, malachite, alabaster, sturgeon, betel, yerba
mate, mica (only incidental mentions in other texts). Building names were checked the same way (verify_tr.py).

## Simulated copies per map (C2C_Sol emulator + the probe's port of the DLL placement, `_work\sim\run_sim.py`)

Min / median / max; Duel 12 seeds, Standard 12 seeds, Huge 6 seeds, medium sea level. Each size is run twice on the
same seeds, without and with the TR resources: **live resources changed: 0 cells** (118 resources x all seeds) on
all three sizes. Tables: `_work\sim\sim_{duel12,std12,huge6}_{TR,base}.tsv`, summaries `*_check.txt`.

| resource | Duel | Standard | Huge | iTilesPer |
|---|---|---|---|---|
| Ginseng | 1/1/2 | 2/3.5/4 | 3/5/6 | 34 |
| Sandalwood | 1/1/2 | 3/3.5/5 | 4/4.5/6 | 26 |
| Cinchona | 1/1/2 | 2/3.5/5 | 3/4/6 | 18 |
| Camphor | 1/2/2 | 2/3/4 | 3/3.5/4 | 22 |
| Cork Oak | 1/1.5/2 | 2/3.5/5 | 4/4.5/6 | 13 |
| Yerba Mate | 1/2/3 | 3/4/5 | 3/4/5 | 11 |
| Betel | 0/1/2 | 1/4/8 | 2/4/9 | 26 |
| Lapis Lazuli | 1/2/2 | 1/3.5/5 | 4/5/6 | 17 |
| Opals | 1/2/2 | 2/3.5/4 | 4/4.5/6 | 80 |
| Nitre | 1/2/2 | 2/4/4 | 3/4/4 | 53 |
| Guano | 1/2/3 | 2/4/5 | 4/4/5 | 21 |
| Malachite | 1/1/2 | 3/3/4 | 4/4.5/6 | 61 |
| Alabaster | 1/1/2 | 2/3/4 | 4/4.5/5 | 90 |
| Mica | 1/2/2 | 3/3/5 | 3/4.5/6 | 122 |
| Oysters | 2/2/3 | 3/3/4 | 4/4/4 | 240 |
| Red Coral | 2/2/2 | 3/3/4 | 3/4/4 | 122 |
| Sturgeon | 2/2/3 | 3/3/4 | 3/4/4 | 143 |

Betel varies most (the jungle belt differs from map to map; one Duel seed had no free jungle plot - 0 copies);
lapis (hills of rocky / jagged / barren / badland / scrub / desert only) can drop to 1 on a Standard map.

## Resources

| resource | where (terrain rule) | reveal / trade | plot F/P/C | health / happy | chain |
|---|---|---|---|---|---|
| Ginseng | forest, ancient forest on grassland / taiga / plains, latitude 5+ | Gathering / Naturopathy | 0/0/3 | +1 health | plant |
| Sandalwood | savanna on grassland / plains / scrub / rocky | Gathering / Monsoon Sailing (TQ) | 0/1/2 | +1 happy | plant |
| Cinchona | forest, ancient forest, jungle on grassland / plains / lush / muddy HILLS | Physic Gardens (TB) / Physic Gardens | 0/0/3 | - | plant |
| Camphor | lush; forest, ancient forest, bamboo on lush / muddy / marsh | Gathering / Distillation (TH) | 0/1/2 | - | plant |
| Cork Oak | forest, young forest, savanna on plains / scrub / rocky | Gathering / Fermentation | 0/1/2 | - | plant |
| Yerba Mate | forest, young forest, jungle on lush / muddy / marsh | Gathering / Spice Trade | 1/0/2 | - | plant |
| Betel | jungle, swamp, bamboo on grassland / lush / muddy / marsh | Gathering / Naturopathy | 0/0/3 | -1 health, +1 happy | plant |
| Lapis Lazuli | rocky, jagged, barren, badland, scrub, desert HILLS | Mining / Caravan Trade (TP) | 0/0/3 | +1 happy | mine |
| Opals | desert, scrub, badland, dunes, barren | Mining / Mining | 0/0/3 | +1 happy | mine |
| Nitre | salt flats, desert; caves on grassland / plains / scrub / rocky / barren / badland | Alchemy / Gunpowder | 0/2/1 | - | salt |
| Guano | desert, barren, rocky, scrub, dunes, salt flats, COASTAL only | Agriculture / Mineral Fertilizers (TF) | 1/1/1 | - | salt |
| Malachite | desert, scrub, plains, grassland, taiga, rocky HILLS | Mining / Glazing (TG) | 0/1/2 | - | mine |
| Alabaster | plains, scrub, desert, rocky | Hard Hammer Percussion / Sculpture | 0/2/1 | - | quarry |
| Mica | tundra, taiga, jagged, permafrost, rocky | Mining / Mining | 0/2/1 | - | mine |
| Oysters | coast (all variants) + lake shore, latitude 0-9, area 10+ | Trap Fishing / Fishing | 2/0/1 | +1 health | sea |
| Red Coral | coast (all variants), latitude 3-7, area 10+ | Trap Fishing / Trade | 0/0/3 | +1 happy | sea |
| Sturgeon | coast (all variants), lake shore, lake, latitude 6-11, area 4+ | Trap Fishing / Fishing | 2/0/1 | +1 health | sea |

## Buildings (22: 20 ordinary, 2 World Wonders; all need the resource in the city radius)

| building | resource | tech (cost column) | cost | effect |
|---|---|---|---|---|
| Red Ginseng Steamery | ginseng | Ancient Medicine (36) | 243 | +1 health, +2 gold |
| Sandalwood Carvers | sandalwood | Sculpture (26) | 160 | +2 culture, +1 gold |
| Attar Distillery | sandalwood | Distillation (45) | 332 | provides Perfume, +1 happy |
| Quinine Works | cinchona | Chemistry (56) | 495 | -15 disease/turn, +1 health |
| Cinchona Plantation | cinchona | Scientific Expeditions (59) | 555 | +1 food, +3 gold |
| Camphor Still | camphor | Distillation (45) | 332 | +3 gold, -5 disease/turn |
| Celluloid Works | camphor | Organic Chemistry (64) | 680 | +2 production, +2 culture, +2 air pollution |
| Cork Workshop | cork oak | Glass Blowing (31) | 200 | +1 gold, +1 happy with Alcohol |
| Yerba Mill | yerba mate | Colonialism (53) | 440 | +1 happy, +5 percent production |
| Betel Vine House | betel | Spice Trade (36) | 243 | +2 gold, +1 culture |
| Ultramarine Grinder | lapis | Oil Painting (51) | 410 | +3 culture, +2 percent culture (review R7: was +10 percent) |
| Lapis Mines of Sar-i Sang (WW) | lapis | Caravan Trade (25) | 918 | 2 Lapis to trade, +1 trade route, +3 gold, tourism |
| Opal Cutters | opals | Currency (33) | 216 | +2 percent gold, +3 gold (review R7: was +10 percent, +1 gold) |
| Nitrary | nitre | Gunpowder (51) | 410 | +10 percent military production; obsolete Nitrogen Fixation (TF, 73) |
| Guano Depot | guano | Mineral Fertilizers (65) | 710 | provides Fertilizers, +1 food |
| Chincha Islands Guano Works (WW) | guano | Mineral Fertilizers (65) | 4260 | 2 Fertilizers to trade, +25 percent gold |
| Malachite Lapidary Works | malachite | Romanticism (62) | 630 | +3 culture, +2 gold |
| Alabaster Workshop | alabaster | Sculpture (26) | 160 | +1 culture, +1 Great Artist point |
| Mica Splitting Works | mica | Electricity (67) | 770 | +5 percent production, +2 gold |
| Oyster Beds | oysters | Seafaring (30) | 192 | +2 food, +1 gold |
| Coral Carvers | red coral | Monsoon Sailing (36) | 243 | +3 gold, +1 culture |
| Caviar House | sturgeon | Food Preservation (63) | 655 | +1 happy, +3 gold |

Envelope: compared with the live resource buildings Plantation (Tea) / Grove (Maple) (cost 243, +2 food +1 gold,
+-1 health), Pearl Diver, Clam Diggers, Salt Quarry (+4 gold), Marble Quarry, Mine (Sulphur), Herbalist (-10
disease at column 44), Perfume Maker and Fertilizer Plant (`content\r3\showb.py`). Effects are of the same size.
Wonder names checked: no "Sar-i Sang" or "Chincha" anywhere in the game.

## Sources of the facts (texts are paraphrase; no quotations are used)

Pliny the Elder, Natural History 9.168 (Sergius Orata), 32.21-23 (coral and India), 37.81-82 (Nonius' opal);
Cennino Cennini, Il Libro dell'Arte (c. 1400), on extracting ultramarine; Garcilaso de la Vega, Comentarios Reales
(1609), on the Inca protection of guano birds; Robert Hooke, Micrographia (1665), observation 18 (cork, "cells");
Pelletier and Caventou 1820 (quinine); C. R. Markham, Peruvian Bark (1880), and the Ledger / Manuel Incra Mamani
seeds (1865); IARC Monographs vol. 85 / 100E (areca nut, Group 1, IARC = the WHO cancer agency); CITES Appendix II
listing of all sturgeons (1998); IUCN 2010 assessment (sturgeons the most threatened group); Lavoisier at the Regie
des poudres from 1775; Hyatt patent 1870, Parkesine 1862; Malachite Room, Winter Palace, 1838-39 (A. Bryullov);
Coober Pedy opal 1915, White Cliffs 1890; the Empress of China voyage of 1784 (ginseng cargo); Lafitau's find of
American ginseng (1716); Japanese camphor monopoly in Taiwan (1899); War of the Pacific 1879-84; Chincha Islands War
(Spanish occupation 1864). General references: standard encyclopaedia articles on each subject.

## What I am less sure of (worth a fact-checker's look)

* Red ginseng: that the Joseon government taxed and limited the export (the general shape is well attested; I give no
  institution names or dates). Kaesong merchants' dominance is well attested.
* Tipu Sultan declaring sandalwood a "royal tree" in 1792 - widely repeated, primary source not seen.
* Torre del Greco's first coral factory in 1805 (the pedia only says "after a coral factory was set up there in 1805").
* Betel stains in Philippine burials "thousands of years old" (Duyong Cave, about 4,600 years) - kept vague on purpose.
* Mica: "most of the world's sheet mica" from Bihar in the first half of the 20th century - standard claim.

## Open, for the coordinator / bench owner

1. Validator: `hz_validate.py staging\TR` ends with **ERRORS 17** - all 17 are the `glyph` rows of `art_TR.tsv`
   ("kind 'glyph' is not one of icon, splash, event, portrait, flag, model"). The brief asks for these rows, so they
   stay; the validator (and probably the art catalogue / painter tooling) has to learn the kind. Warnings: 17 "model
   not staged yet" (expected) and 17 "nothing in this batch has this art id" for the `hz_bn_*` model rows (the
   validator does not yet tie a model row to the art define's NIF path). Everything else is clean: costs, tag
   paths, names, bonus rules, art defines (XSD), merge entries.
2. Font: patch cells 233-249 of `GameFont.tga` and `GameFont_75.tga` from the `glyph` art (T9, test G2).
3. Game tests G1-G9 of ENGINE_FACTS_R7_BONUS (d); G5 (merge entries) first - the buildings do not depend on it.
4. Old games: no copies appear on an existing map except by the engine's slow discovery; the one-time placement
   event is batch TX's / r7-python's (ENGINE_FACTS (c).2). All inputs it needs are in the bonus XML.
5. Text `TXT_KEY_SIGN_EVENT_SALTPETER_1` keeps the BtS event's "Saltpeter" sign; our resource is "Nitre".
6. The Nitrary obsoletes with `TECH_HZ_NITROGEN_FIXATION` (batch TF's technology, cost column 73) - a cross-batch
   Type reference allowed by the guide (any TECH_HZ_* of the plan may be an ObsoleteTech).
