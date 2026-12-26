# Batch JT - the Tile (round 14 "Cavalcade", Part I thread) - author r14-th2, 2026-12-05

Generator `_work\gen_jt.py` (ONE table) + writer `_work\emit_r14t.py` (copy of RK's emit, round-14 paths, prices from
`content\r14\tools\cost_r14.py`, own plan check). Outputs: `Modules\Horizons\Horizons_JT_CIV4BuildingInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_JT_CIV4GameText.xml`, `techs_JT.tsv`, `_work\art_JT.tsv`.
State: validator `ERRORS: 0  WARNINGS: 0`; `cost_r14.py check` 0 PRICE / WEAK; `names_r14.py --batch JT` 0 clashes
(all 13 Types/names claimed for JT); own check (plan rows, homes >= column 40, pedia lengths, quote length) 0 problems.

## 1. The list (every building on its plan technology; no row changed)

| Type | name | kind | tech (col) | iCost | gates | effect |
|---|---|---|---|---|---|---|
| BUILDING_HZ_TILE_KILN | Tile Kiln | REG | Roof Tiles (46) | 280 | Bonus Clay | +2 prod, +1 gold, flammability -10 (once), air poll 1; replaced by Roofing Tile Works |
| BUILDING_HZ_TILERS_YARD | Tiler's Yard | REG | Roof Tiles | 280 | - | maintenance -5 percent, +1 health, flammability -5; replaced by Slater's Yard |
| BUILDING_HZ_ANTEFIX_WORKSHOP | Antefix Workshop | REG | Roof Tiles | 280 | PrereqOr Tile Kiln / Roofing Tile Works | +2 culture, +1 gold, tourism 1 |
| BUILDING_HZ_CARPENTERS_FRAMING_YARD | Carpenter's Framing Yard | REG | Roof Trusses (47) | 280 | PrereqBonuses Wood / Prime Timber | +1 prod, +5 percent prod, flammability +5 |
| BUILDING_HZ_GREAT_BARN | Great Barn | REG | Roof Trusses | 280 | - | food kept 10 percent, +1 gold, flammability +5 |
| BUILDING_HZ_BASILICA_ULPIA | Basilica Ulpia | WW | Roof Trusses | 1680 | pop 6, Carpenter's Framing Yard in city | +4 gold, +3 culture, +10 percent gold, +2 happy, +1 trade route, Statesman 2, crime -5, tourism 2 (value 15.5 vs 13.4 = 1.16 x) |
| BUILDING_HZ_PLUMBERY | Plumbery | REG | Lead Roofing (61) | 380 | PrereqBonuses Lead Ore / Lead Ingots | +2 prod, +2 health, disease -2, air poll 1 |
| BUILDING_HZ_SPIRE_WRIGHTS_LODGE | Spire Wrights' Lodge | REG | Lead Roofing | 380 | - | +3 culture, +1 happy, tourism 1 |
| BUILDING_HZ_HOSPICES_DE_BEAUNE | Hospices de Beaune | WW | Lead Roofing | 2280 | pop 7, PrereqOr Tiler's Yard / Slater's Yard | +3 gold, +2 culture, +3 health, +2 happy, 2 Doctor slots, disease -10, tourism 2 (17.2 vs 15.3 = 1.12 x) |
| BUILDING_HZ_CAPSTONE_TILE | Roofers' Guildhall | NW capstone | Lead Roofing | 760 | PrereqAmountBuildings 2 Antefix Workshop + 2 Carpenter's Framing Yard, bForceNoPrereqScaling | every Antefix Workshop +1 culture, every Framing Yard +1 gold (8.4 vs 7.6 = 1.10 x) |
| BUILDING_HZ_SLATE_QUARRY | Slate Quarry | REG | Slate Quarrying (79) | 580 | PrereqOrTerrain Hill / Peak | +3 prod, +2 gold, air poll 1 |
| BUILDING_HZ_SLATERS_YARD | Slater's Yard | REG | Slate Quarrying | 580 | - | maintenance -10 percent, +2 health, flammability -15; replaces Tiler's Yard |
| BUILDING_HZ_ROOFING_TILE_WORKS | Roofing Tile Works | REG | Slate Quarrying | 580 | Bonus Clay | +4 prod, +2 gold, flammability -15, air poll 2; replaces Tile Kiln |

Chains (inside the thread, by `ReplacementBuildings` on the older building; no free hand-over, no ObsoleteTech): Tile
Kiln -> Roofing Tile Works; Tiler's Yard -> Slater's Yard. Gates that name a replaced building list the whole line in
`PrereqOrBuildings` (Antefix Workshop, Hospices de Beaune). The capstone's prerequisites are the two buildings that are
never replaced (Antefix Workshop, Carpenter's Framing Yard). No building obsoletes into a core target (none obsoletes).
Capstone: one World Wonder per technology kept (Basilica Ulpia on Roof Trusses, Hospices on Lead Roofing; the capstone
shares Lead Roofing as the plan sets it). Decision 12 date check: Basilica Ulpia (AD 112-113) Classical on a Classical
tech; Hospices (1443-1452) Medieval on a Medieval tech - both inside their era, no re-home.
Plan effect phrases changed: Carpenter's Framing Yard "cheaper large buildings" -> production percent (no clean
precedent for a cost cut on a class of buildings); Spire Wrights' Lodge "cheaper cathedrals" -> happiness (cathedrals
are per religion; a list would be long and fragile); Plumbery "some lead sickness" -> air pollution beside its health.

## 2. Technologies (rows are the plan's; texts here) - `techs_JT.tsv`

| tech | advisor | flavours | quote |
|---|---|---|---|
| TECH_HZ_ROOF_TILES | ECONOMY | PRODUCTION 4, GROWTH 3, CULTURE 2 | Luke 5:19 KJV ("through the tiling") |
| TECH_HZ_ROOF_TRUSSES | ECONOMY | PRODUCTION 5, CULTURE 3 | Vitruvius IV.2.1 (Morgan 1914) |
| TECH_HZ_LEAD_ROOFING | ECONOMY | PRODUCTION 4, GROWTH 3, CULTURE 3 | Vitruvius VIII.6.11 (Morgan 1914) |
| TECH_HZ_SLATE_QUARRYING | ECONOMY | PRODUCTION 5, GOLD 3 | window cards of the Penrhyn strike 1900-1903 (primary-document epigraph) |

No tech effects (whitelist not used). Plan rows look sound; nothing for the coordinator.

## 3. Sources (all fetched 2026-12-05 by this author; quotations checked verbatim in the fetched text)

- Luke 5:19 KJV: https://www.kingjamesbibleonline.org/Luke-5-19/
- Vitruvius, Ten Books on Architecture, trans. M. H. Morgan (1914): https://www.gutenberg.org/cache/epub/20239/pg20239.txt
  (Book IV ch. 2 sec. 1 timber terms - "Under the roof, if the span is pretty large, are the crossbeams and struts; if
  it is of moderate extent, only the ridgepole..."; Book VIII ch. 6 secs. 10-11 plumbers' pallor, clay pipes)
- https://en.wikipedia.org/wiki/List_of_Greco-Roman_roofs (redirects to the list of ancient roofs): trusses in Sicily
  from about 550 BC, Roman trussed roofs over 30 m, 3 x prop-and-lintel spans; Basilica Ulpia 113 AD truss 25.16 m;
  Old St Peter's 330 AD truss
- https://en.wikipedia.org/wiki/Basilica_Ulpia : Forum of Trajan, named for Marcus Ulpius Traianus, justice /
  commerce / emperor, 117 x 55 m, largest in Rome, nave + four aisles, precious marbles, gilded bronze roof tiles,
  Libertatis apse, Dacian trophies, model for Constantine, political life moved
- https://en.wikipedia.org/wiki/Trajan%27s_Forum : Apollodorus of Damascus; after Dacia (106); inaugurated 112
- https://en.wikipedia.org/wiki/Hospices_de_Beaune : founded 4 Aug 1443 by Nicolas Rolin and Guigone de Salins; Arras
  1435, ecorcheurs; consecrated 31 Dec 1452; hospital until 1971; glazed tiles in four colours (red, brown, yellow,
  green); Room of the Poor 50 x 14 x 16 m, boat-shaped painted frame; chapel in view of beds; auction since 1859
- https://en.wikipedia.org/wiki/Imbrex_and_tegula : tegula / imbrex, antefixes, moulds and wire, legion stamps (Legio XX,
  Merseyside 1993, 300 kg), recycled into mortar, Greeks first
- https://en.wikipedia.org/wiki/Roof_tiles : Neolithic Greece and China independently; Lerna House of the Tiles;
  Corinth temples 700-650 BC, spread within 50 years; Britain after AD 43, Fishbourne; China roof emphasis;
  interlocking tiles from the 1840s, tile press, Marseille / Ludowici patterns; Georg Plebst, Mangalore 1860
- https://en.wikipedia.org/wiki/Antefix : etymology antefigere, anthemion, terracotta heads, Gorgon to ward off evil,
  maenads / satyrs alternated, Augustan billy goats
- https://en.wikipedia.org/wiki/Timber_roof_truss and https://en.wikipedia.org/wiki/Truss : tie beam, king / queen post
- https://en.wikipedia.org/wiki/Timber_framing : scribe carpentry 12th-19th c., each timber numbered, to North America
- https://en.wikipedia.org/wiki/Tithe_barn : tenth of produce, aisled barn 12th-13th c. from royal / market halls,
  Roman horrea; https://en.wikipedia.org/wiki/Great_Coxwell_Barn : c. 1292, Beaulieu Abbey, 152 ft (46 m), Cotswold
  stone, timber posts and roof frame, Stonesfield slate, dissolution 1538, National Trust
- https://en.wikipedia.org/wiki/Plumber : plumbum; Roman lead roofs / conduits / baths; medieval lead workers =
  plumbers; Gilbert de Westminster covering the pantry roof with lead
- https://en.wikipedia.org/wiki/Spire : 12th-c. pyramid spires, masonry (Salisbury) or lead-covered wood (Notre-Dame de
  Paris), fleches; https://en.wikipedia.org/wiki/Lead : sheet lead for roofing, flashing, gutters
- https://en.wikipedia.org/wiki/Slate : cleavage; nails to battens (England, Wales) / sarking (Scotland), copper nails
- https://en.wikipedia.org/wiki/Slate_industry_in_Wales : Segontium; 16th-c. exports from Beaumaris / Caernarfon to
  Ireland; growth from early 18th c.; Penrhyn and Dinorwic the two largest quarries; 1898 17,000 men, half a million
  tons; galleries from 1799 (9-21 m); Greaves machines in the 1850s; splitting by mallet and chisel; strike 1900-03;
  UNESCO 28 July 2021; "There is no traitor in this house" cards
- https://en.wikipedia.org/wiki/Penrhyn_Quarry : 1770s Richard Pennant; pit nearly 1 mile x 1,200 ft, nearly 3,000 men;
  Great Strike from 22 Nov 1900, longest dispute in British industrial history; "Nid oes bradwr yn y ty hwn"
- https://en.wikipedia.org/wiki/Worshipful_Company_of_Tylers_and_Bricklayers : craft by 1416, charter 1568, Great Fire
- https://en.wikipedia.org/wiki/Compagnons_du_Devoir : Middle Ages, Tour de France, masterpiece to the board

Dropped as unconfirmed: Angevin (Angers / Trelaze) slate (the fetched page says nothing of slate); "trusses of 25 m"
is kept because the ancient-roofs list gives 25.16 m for the Basilica Ulpia.

## 4. Art (`_work\art_JT.tsv`): 4 tech icons, 13 building icons, 3 splashes (2 WW + capstone, as RK).
