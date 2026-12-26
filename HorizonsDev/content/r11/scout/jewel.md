# Domain `jewel` - the Jewel (luxury crafts)

Scout: `r11-scout-work`, 2026-11-28. Rows: `scout\candidates_r11-scout-work.tsv` (domain `jewel`, 11 rows). Method,
grid and cut-off as in `guild.md`.

## What exists (enabled; column)

| tech | era | col | what it holds (luxury content) |
|---|---|---|---|
| Bone Working / Carving / Soft-Hammer Percussion | Prehistoric | 5-8 | Ivory, Jade, Gemstone, Gold/Silver Ore; Jade Carver |
| Personal Adornments / Bead Making / Barter / Trap Fishing | Prehistoric | 8-11 | **Jeweler**, Jewelry, Lacquerware, Pearls, Amber |
| Mining / Metal Casting / Ornamentation | Ancient | 22-28 | Diamond, Sapphires, **Gemcutter**; Gold Wares; Fake Gems |
| Brass Working / Currency / Monsoon Sailing | Anc.-Class. | 31-39 | electrum; Opal Cutters; Coral Carvers |
| Guilds / Banking | Medieval | 49-53 | Lacquerware Workshop; Guild (Goldsmiths) |
| Romanticism / Industrialism / Motion Pictures | Ind.-Atomic | 71-86 | Malachite Lapidary Works, Fashion House, Civilized Jewelers |
| Graphene Alloys / Supercharged Crystallography | Info.-Nano. | 120-134 | **Synthetic Diamond**, Bulk Diamond Plant; Neptunian Diamond Works |

**Searched**: gem, jewel, gold, silver, enamel, cloison, lacquer, amber, ivory, pearl, coral, jade, crystal, diamond,
ruby, sapphire, cameo, filigree, lapidar, luxur, ornament, adorn, fashion, couture, celluloid, plastic; texts for
Pala d'Oro, Peacock Throne, Gobelins, Meissen, Sevres, Limoges, Verneuil, Mikimoto, Celluloid (a Celluloid Works
building exists). Result: every luxury material is a PREHISTORIC resource; no tech after Ornamentation (28) is about
luxury crafts.

## Candidates in historical order

1. **Goldsmithing** (Ancient, B) - granulation at Ur, filigree, gold leaf, the touchstone. from Metal Casting
   (+Ornamentation); to Currency (electrum coins), Mosaic Working (gold-glass tesserae).
2. **Enamelling** (Medieval, A) - cloisonne to the Pala d'Oro, Limoges, Theophilus. from Glass Blowing (+Smithing);
   to Heraldry (heraldic 'enamels', the Plantagenet plaque), Stained Glass.
3. **Gem Cutting** (Renaissance, A) - table, rose and brilliant cuts, Antwerp, Golconda. from Optics (+Guilds); to
   Marine Chronometer (jewel bearings 1704, H4's diamond pallets).
4. **Royal Manufactories** (Renaissance, B) - Gobelins, mirror works, Meissen, Sevres. from Divine Right (+Guilds);
   to Mercantilism. Touches the Kiln.
5. **Haute Couture** (Industrial, C) - Worth 1858, the Chambre Syndicale 1868. from Jacquard Loom (+Synthetic
   Dyes); to Consumerism.
6. **Synthetic Gems** (Industrial, A) - Verneuil 1902, Czochralski 1916. from Aluminum Smelting; to Laser (ruby
   laser 1960), Semiconductors (silicon crystal pulling).
7. **Pearl Culture** (Industrial, B) - Saville-Kent, Mikimoto 1893, Mise and Nishikawa 1907. from Marine Biology
   (+Oceanography); to Aquaculture.
8. **Celluloid** (Industrial, C) - Parkesine 1862, celluloid 1870, roll film 1889. from Organic Chemistry
   (+Vulcanization); to Motion Pictures, Plastics. Overlaps Plastics' pedia.
9. **Diamond Synthesis** (Atomic, B) - ASEA 1953, GE 1954, CVD diamond. from Advanced Metallurgy (+Physical
   Chemistry); to Graphene Alloys.
10. **Microgravity Crystal Growth** (Nanotech, B) - Skylab 1973-74, Spacelab, ISS. from Commercial Spaceflight
    (+Space Stations); to Supercharged Crystallography.
11. **Diamond Mechanosynthesis** (Transhuman, C) - Drexler 1992, Merkle and Freitas 2003-07 (proposal). from
    Molecular Machines (+Nanorobotics); to Atomic Scale Engineering.

## The thread I would pick (8)

Goldsmithing - Enamelling - Gem Cutting - Royal Manufactories - Synthetic Gems - Pearl Culture - Diamond Synthesis
- Microgravity Crystal Growth. Six eras. Why: luxury goods are everywhere in C2C as prehistoric resources, but the
crafts that turned them into treasure, and the science that later made gems by the ton, are absent; the thread has
a strong "luxury becomes technology" line (jewel bearings -> chronometer, synthetic ruby -> laser, crystal pulling
-> chips, space crystals -> Supercharged Crystallography) that gives every step a real `to`.

**In space:** Microgravity Crystal Growth is the payoff - an Orbital Crystal Furnace yields a new luxury resource
"Orbital Crystals" (happiness for 300+ citizens, trade value to Earth) and helps space science; Diamond Synthesis
(and, if wanted, Mechanosynthesis) feeds diamond windows and hulls.

## Besides buildings

* **Resources**: Cultured Pearls, Synthetic Rubies, Orbital Crystals (space); re-home Synthetic Diamond (Graphene
  Alloys -> Diamond Synthesis).
* **Civics** (Economy): "Sumptuary Laws" (luxury happiness capped, gold bonus), "Luxury Trade" (luxuries give gold).
  The existing jewellers' corporation (Civilized Jewelers) could consume Cultured Pearls and Synthetic Gems.
* **Units / quest / event**: Ama Divers (Pearl Culture); a "Crown Jewels" quest (Diamond, Sapphires, Pearls, Gold
  Wares in one city: a world-unique regalia wonder); event "The Great Diamond Heist".

## Doubts

* **Royal Manufactories** overlaps the Kiln domain (porcelain, mirror glass); one domain should own it - I keep it
  here because its subject is luxury as a state industry.
* **Celluloid** and **Haute Couture** are spare (C): Plastics' pedia tells the ivory story; Fashion House content
  exists at Industrialism. Ivory protection (CITES) belongs to the Naturalist line; lacquer has no later step.
* **Goldsmithing -> Currency** is defensible, not compelling; room is columns 29-34 (decision 3 allows 25 on).
* Scout-science proposes `TECH_HZ_PEARL_FISHERIES` (Classical pearl diving, domain `net`); distinct from my Pearl
  Culture (Industrial farming of pearls) - the two could chain.
