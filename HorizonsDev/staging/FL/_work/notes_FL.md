# Batch FL - round 17 "Mosaic", Classical (author r17-a3, 2026-12-19)

18 plan technologies (thin_techs_r17.tsv, batch FL), need 25, staged 25: 18 ordinary, 1 National Wonder, 6 World
Wonders (wonders 7 of 25 = 0.28). Ordinary with production 8 of 18 = 0.44. All texts and numbers live in
`_work\gen_fl.py` (one table; writer `_work\emit_r17.py`); never hand-edit the XML.

Checks (last run 2026-12-19): validator `ERRORS: 0  WARNINGS: 0`; value tool `VALUE: 25 buildings, 0 flagged,
production share 0.44`; cost check `0 PRICE / WEAK line(s)`; names `batch FL: 0 clash(es)`; own `verify_fl.py`
0 faults (18 of 18 plan rows met).

## 1. The list (tech / col; Type; name; kind; gates; effect; real anchor)

| tech (col) | Type | name | kind | gates | effect (gen_fl summary) | anchor |
|---|---|---|---|---|---|---|
| Classical Lifestyle (35) | HZ_FULLONICA | Fullonica | ord | - | +2 prod, +2 gold | Roman fulleries, Pompeii (Stephanus), Ostia |
| Classical Lifestyle (35) | HZ_HADRIANS_VILLA | Hadrian's Villa | WW | - | culture 6, gold 2, prod 2, +2 happy, GA 2, tourism 5 | Tivoli, begun 118/119 AD |
| Alphabet (36) | HZ_LUDUS_LITTERARIUS | Ludus Litterarius | ord | - | +2 research, +2 culture, education 4 | Roman primary school |
| Alphabet (36) | HZ_GORTYN_CODE | Gortyn Code | WW | - | culture 4, gold 2, research 2, +1 happy, GS 2, crime -6, education 4 | Gortyn, Crete, first half 5th c BC |
| Aristocracy (36) | HZ_ANDRON | Andron | ord | - | +1 happy, +3 culture, +10 pct trade route yield, Great Statesman 1 (reviewer) | Greek men's dining room, symposium |
| Aristocracy (36) | HZ_PALACE_OF_AIGAI | Palace of Aigai | WW | - | culture 5, gold 3, +2 happy, -25 maint. here, GS 2, tourism 4 | Vergina, reign of Philip II (4th c BC) |
| Athletics (37) | HZ_HIPPODROME_OF_CONSTANTINOPLE | Hippodrome of Constantinople | WW | - | +3 happy, culture 4, gold 4, tourism 5, GG 2, +2 XP mounted | AD 203 / 324, Istanbul |
| Democracy (38) | HZ_DIKASTERION | Dikasterion | ord | - | +1 happy, +2 culture, -1 gold, crime -1 | Athenian jury courts |
| Democracy (38) | HZ_PNYX | Pnyx | WW | - | +3 happy, culture 5, gold 1, research 1, GS 3, crime -4 | Athens, assemblies from 507 BC |
| Mounted Archery (38) | HZ_COMPOSITE_BOW_WORKSHOP | Composite Bow Workshop | ord | - | +3 prod, +1 gold, +2 XP archer, +1 XP mounted | horn-wood-sinew bow, Scythian bow |
| Mounted Archery (38) | HZ_ROYAL_STUD | Royal Stud | NW | - | +3 prod, +3 food, +2 gold, +1 happy, +3 XP mounted | Nisaean royal herds of Persia (Herodotus c. 430 BC) |
| Stirrup (38) | HZ_LORINERS_WORKSHOP | Loriner's Workshop | ord | - | +3 prod, +1 gold, +2 XP mounted | loriners (bits, spurs, stirrups) |
| Calligraphy (39) | HZ_INK_STICK_WORKSHOP | Ink Stick Workshop | ord | - | +1 prod, +3 culture, +1 research, +1 gold | Chinese inkstick, c. 256 BC finds |
| Philosophy (41) | HZ_EXEDRA | Exedra | ord | - | +2 research, +2 culture, +1 gold, education 3 | Greek exedra (Delos, Epidaurus, Priene) |
| Waterproof Concrete (41) | HZ_POZZOLANA_PIT | Pozzolana Pit | ord | - | +3 prod, +2 gold | pulvis puteolanus, Pozzuoli; Cosa harbour |
| Diversion Weirs (42) | HZ_MILL_RACE | Mill Race | ord | bRiver | +2 prod, +15 pct prod, +1 food | leat from a weir to a mill |
| Insurance (42) | HZ_BOTTOMRY_OFFICE | Bottomry Office | ord | bWater | +5 gold, +15 pct trade routes, preparedness 2 | bottomry loans (Hammurabi, Demosthenes) |
| Insurance (42) | HZ_BURIAL_CLUB | Burial Club | ord | - | +1 happy, +1 gold, +1 culture, disease -1 | Roman collegia as burial societies |
| Mosaic Working (43) | HZ_TESSERAE_CUTTERS_YARD | Tesserae Cutters' Yard | ord | - | +3 prod, +2 culture, +1 gold | cut stone tesserae by c. 200 BC |
| Mosaic Working (43) | HZ_VILLA_ROMANA_DEL_CASALE | Villa Romana del Casale | WW | - | culture 9, gold 3, +3 happy, GA 3, tourism 5 | Piazza Armerina, early 4th c AD |
| Weather Lore (43) | HZ_FISHERMENS_LOOKOUT | Fishermen's Lookout | ord | bWater | +3 food, +1 health, +1 gold, preparedness 4 | Theophrastus, Aratus' Diosemeia (type building, no single site) |
| Geocentrism (44) | HZ_CELESTIAL_GLOBE_WORKSHOP | Celestial Globe Workshop | ord | - | +3 research, +1 prod, +1 culture, education 2 | Almagest VIII.3; Farnese Atlas |
| Window Glass (44) | HZ_HELIOCAMINUS | Heliocaminus | ord | - | +1 happy, +2 health, +1 culture | glazed sun room; Hadrian's Baths with Heliocaminus |
| Catoptrics (45) | HZ_SCHOOL_OF_OPTICS | School of Optics | ord | - | +4 research, education 4 | Pseudo-Euclid and Hero's Catoptrics |
| Memory Arts (45) | HZ_DECLAMATION_HALL | Declamation Hall | ord | - | +3 culture, +2 research, +1 gold, education 3 | Roman declamation, Seneca the Elder |

All Types and names claimed with `names_r17.py --mine FL` (free at claim time); `--batch FL` 0 clashes.

## 2. Wonders (decision 4.3)

- Wonder dates all in the Classical span (-800 .. 500): Pnyx 507 BC on; Gortyn Code first half 5th c BC; Palace of
  Aigai reign of Philip II (359-336 BC); Hadrian's Villa begun 118/119 AD; Hippodrome AD 203 / 324; Villa Romana del
  Casale early 4th c AD. Royal Stud (NW) = the royal herd/stud every kingdom could keep once (Achaemenid Nisaean
  plains as anchor).
- Techs with need 2: Classical Lifestyle, Alphabet, Aristocracy, Democracy, Mosaic Working get one ordinary + one World
  Wonder; Mounted Archery one ordinary + one NW. **Insurance (need 2) gets two ordinary buildings and no wonder**: I
  found no true Classical anchor for insurance - the ancient practice is bottomry contracts and burial clubs, both
  everyday institutions, not monuments; a wonder would have to be invented. The batch still has 7 wonders of 25.
- Athletics (need 1) is a World Wonder: the plan row's only live item is the core Athletic Fields; the Hippodrome is a
  true anchor and Athletics' ww count was low.
- No strong empire-wide effect anywhere: every effect is city-local (the Palace of Aigai's -25 percent maintenance is
  iMaintenanceModifier, city-local). A free Horse on the Royal Stud was tried and dropped: no live building gives a
  strategic animal resource for free (Dog / Cat Breeder are the only animal precedents, not strategic).

## 3. Numbers (decision 4.4 / 4.5) and live neighbours

Prices are the house rule (cost tool, exact). Value per 1,000 iCost from `value_r17.py` (target CLA ordinary
17.7-27.4, NW 21.0-24.4, WW 14.2-22.7). Live neighbour = a core / pack building at the same live column, with its
audit value per 1,000 (`building_values.tsv`).

| item | iCost | per 1,000 | live neighbour (col, per 1,000) |
|---|---|---|---|
| Fullonica | 208 | 18.3 | Parapegma Stone (38, 20.5) - nearest Classical ordinary; col 35 has no core ordinary |
| Hadrian's Villa | 1248 | 17.4 | Archimede's Workshop (36, 9.4); Valley of the Temples (34, pack) |
| Ludus Litterarius | 216 | 20.7 | Auction House (36, -44.6); Barracks (36, -17.8) |
| Gortyn Code | 1296 | 21.3 | Archimede's Workshop (36, 9.4) |
| Andron | 216 | 26.7 | Auction House (36) |
| Palace of Aigai | 1296 | 15.6 | Archimede's Workshop (36, 9.4); Valley of the Temples (pack, 34) - differentiated by maintenance and GS |
| Hippodrome of Constantinople | 1350 | 16.6 | Olympic Games (38, 42.8), Flavian Amphitheatre (38, 51.4) |
| Dikasterion | 234 | 22.1 | Agora (38, 23.1), Colosseum (38) |
| Pnyx | 1404 | 18.8 | Olympic Games (38, 42.8) |
| Composite Bow Workshop | 234 | 19.4 | Knight's Stable (38, 10.9) |
| Royal Stud | 468 | 22.3 | Statue of Champion (NW 38, 31.0), Forbidden Palace (NW 38) |
| Loriner's Workshop | 234 | 18.8 | Knight's Stable (38, 10.9) |
| Ink Stick Workshop | 243 | 19.3 | Calligraphy School (39, 56.3) |
| Exedra | 252 | 19.7 | Stoa (pack, 40, 35.3) - Exedra adds gold, Stoa has happiness / GP / more education |
| Pozzolana Pit | 252 | 19.4 | Waterproof Cement Maker (41, 23.8), Aqueduct (41, 49.3) |
| Mill Race | 261 | 19.9 | Carpet Maker (42, 35.1) |
| Bottomry Office | 261 | 18.2 | Insurance Office (42, -16.7) |
| Burial Club | 261 | 24.2 | Insurance Office (42, -16.7) |
| Tesserae Cutters' Yard | 270 | 19.6 | Mosaic Workshop (43, 2.3) |
| Villa Romana del Casale | 1620 | 16.3 | Pir-e Naraki (43) |
| Fishermen's Lookout | 270 | 21.1 | Weather Vanes (43, 28.4) |
| Celestial Globe Workshop | 280 | 19.1 | Ballroom (44, 14.1); Almagest (WW 44, 9.8) |
| Heliocaminus | 280 | 20.4 | Glazier's Shop (pack 44, 12.9) |
| School of Optics | 280 | 18.9 | Mirror Maker's Workshop (pack 45, 18.8) |
| Declamation Hall | 280 | 19.9 | Mnemonist's School (pack 45, 14.8) |

Earlier flags fixed by tuning: Andron NEAR-DUPLICATE of Northern Vineyard (gold raised), Palace of Aigai DOMINATED by
Hadrian's Villa then by Valley of the Temples (production dropped, maintenance added), Exedra DOMINATED by Stoa (GP and
happiness dropped, gold added), Heliocaminus DOMINATED by Burial Ground / NEAR-DUPLICATE of Public Pool (health 2),
Dikasterion and Burial Club ABOVE-P75 (crime -1, disease -1), several BELOW-MEDIAN raised by one yield.

## 4. Gates and life (decisions 4.6 / 4.7)

- No religion / civic / corporation / resource gate. Water gates only where water is the point: Mill Race `bRiver`,
  Bottomry Office and Fishermen's Lookout `bWater` (coastal).
- No ObsoleteTech on any item (ordinary stand forever beside their neighbours; wonders never obsolete), so R17-LIFE
  cannot fail. Stands beside: Fullonica beside the Weaver / Seamstress line; Ludus Litterarius beside Stoa / Lyceum and
  later schools (does not replace them); Andron beside Agora; Dikasterion beside Courthouse; Composite Bow Workshop
  and Loriner's Workshop beside Barracks / Knight's Stable; Ink Stick Workshop beside Calligraphy School; Exedra beside
  Stoa; Pozzolana Pit beside Waterproof Cement Maker; Mill Race beside Watermill; Bottomry Office and Burial Club beside
  Insurance Office; Tesserae Cutters' Yard beside Mosaic Workshop; Fishermen's Lookout beside Weather Vanes; Celestial
  Globe Workshop beside Almagest / Orrery; Heliocaminus beside Glazier's Shop and Public Pool; School of Optics beside
  Mirror Maker's Workshop; Declamation Hall beside Mnemonist's School. No requirement on a live building, so no
  replacement chain is needed.

## 5. Sources (all fetched 2026-12-19, text kept under `_work\src\`)

Every date, place, name and number in the Civilopedia texts was checked against these files (grep), and texts were
cut where a claim was not in a source (e.g. the urine tax, the Heliastic Oath, "no appeal", "first long journey").

- Fullonica: https://en.wikipedia.org/wiki/Fullo , https://en.wikipedia.org/wiki/Fulling
- Hadrian's Villa: https://en.wikipedia.org/wiki/Hadrian%27s_Villa
- Ludus Litterarius: https://en.wikipedia.org/wiki/Ludus_%28ancient_Rome%29 , https://en.wikipedia.org/wiki/Education_in_ancient_Rome
- Gortyn Code: https://en.wikipedia.org/wiki/Gortyn_code
- Andron: https://en.wikipedia.org/wiki/Andron_%28architecture%29 , https://en.wikipedia.org/wiki/Symposium_%28ancient_Greece%29
- Palace of Aigai: https://en.wikipedia.org/wiki/Aegae_%28Macedonia%29
- Hippodrome: https://en.wikipedia.org/wiki/Hippodrome_of_Constantinople
- Dikasterion: https://en.wikipedia.org/wiki/Dikasterion
- Pnyx: https://en.wikipedia.org/wiki/Pnyx
- Composite Bow Workshop: https://en.wikipedia.org/wiki/Composite_bow
- Royal Stud: https://en.wikipedia.org/wiki/Nisean_horse
- Loriner's Workshop: https://en.wikipedia.org/wiki/Worshipful_Company_of_Loriners , https://en.wikipedia.org/wiki/Stirrup , https://en.wikipedia.org/wiki/Bit_%28horse%29
- Ink Stick Workshop: https://en.wikipedia.org/wiki/Inkstick
- Exedra: https://en.wikipedia.org/wiki/Exedra (+ Hadrian's Villa for the Building with Three Exedras)
- Pozzolana Pit: https://en.wikipedia.org/wiki/Pozzolana
- Mill Race: https://en.wikipedia.org/wiki/Leat
- Bottomry Office: https://en.wikipedia.org/wiki/Bottomry
- Burial Club: https://en.wikipedia.org/wiki/Burial_society , https://en.wikipedia.org/wiki/Collegium_%28ancient_Rome%29
- Tesserae Cutters' Yard: https://en.wikipedia.org/wiki/Tessera
- Villa Romana del Casale: https://en.wikipedia.org/wiki/Villa_Romana_del_Casale
- Fishermen's Lookout: https://en.wikipedia.org/wiki/Aratus , https://en.wikipedia.org/wiki/Theophrastus , https://en.wikipedia.org/wiki/Weather_lore
- Celestial Globe Workshop: https://en.wikipedia.org/wiki/Celestial_globe , https://en.wikipedia.org/wiki/Farnese_Atlas
- Heliocaminus: https://en.wikipedia.org/wiki/Solar_furnace , https://en.wikipedia.org/wiki/Roman_glass , Hadrian's Villa
- School of Optics: https://en.wikipedia.org/wiki/Catoptrics
- Declamation Hall: https://en.wikipedia.org/wiki/Declamation , https://en.wikipedia.org/wiki/Seneca_the_Elder
- Read but unused: Babylonian astronomical diaries, Columella, Han dynasty, Symposium, Tower of the Winds, Vilicus.

## 6. Art

`_work\art_FL.tsv`: one icon row per building (25), one splash row per wonder (7), `brief` with era, place and
palette for wonders. Silhouettes differ: pool and half-dome (Hadrian), curved inscribed wall (Gortyn), colonnaded
court (Aigai), U-shaped track with obelisk (Hippodrome), rock-cut platform (Pnyx), stallion (Royal Stud), hunt mosaic
panel (Casale). Button art defines staged in `Modules\Horizons\Horizons_FL_CIV4ArtDefines_Building.xml`
(`Art/Interface/Buttons/Horizons/hz_<name>.dds`; the pictures come from the painters).

## 7. Doubts for the coordinator

- Insurance has no wonder (see 2). If a wonder is wanted, it would need a non-Classical anchor.
- Fishermen's Lookout is a type building (no single real lookout is named); the text says so.
- The Hippodrome gives Great General points (GG 2) - a racecourse-to-generals link is thin; it can be dropped for
  +1 gold if the coordinator prefers.
