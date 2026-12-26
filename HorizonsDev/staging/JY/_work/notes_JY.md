# Batch JY - thread "the Type" (round 14 "Cavalcade", Part I) - author r14-th4, 2026-12-05

Generator `_work\gen_jy.py` (+ `emit_jy.py`); own checks `_work\verify_jy.py`; sources fetched into `_work\src\`
(Wikipedia / Wikiquote pages as text, first line = URL; `_work\fetch.py`). Outputs: `Modules\Horizons\Horizons_JY_CIV4BuildingInfos.xml`,
`XML\GameText\Modules\Horizons\Horizons_JY_CIV4GameText.xml`, `techs_JY.tsv` (batch root, as RK), `_work\art_JY.tsv`.
State: validator `ERRORS: 0  WARNINGS: 0`; `cost_r14.py check`: 0 PRICE / WEAK; `names_r14.py --batch JY`: 0 clashes
(all 13 names claimed for JY); `verify_jy.py`: 0 / 0.

## 1. The list (every name claimed with `names_r14.py --mine JY`)

| Type | name | kind | tech (column, cost_col) | gates | effect | chain |
|---|---|---|---|---|---|---|
| BUILDING_HZ_PUNCHCUTTERS_BENCH | Punchcutter's Bench | REG 580 | Punchcutting (78, 60) | - | +2 research +2 culture, education 5 | obsolete at Phototypesetting -> Type Design Studio |
| BUILDING_HZ_TYPE_FOUNDRY | Type Foundry | REG 580 | Punchcutting | - | +2 production +2 gold, +25 pct production of BUILDING_BOOK_PUBLISHER, air pollution 1 | obsolete at Hot Metal Typesetting -> Matrix Works |
| BUILDING_HZ_SPECIMEN_ROOM | Specimen Room | REG 580 | Punchcutting | - | +1 gold +2 culture, iTradeRouteModifier 10 | never obsolete (capstone prerequisite) |
| BUILDING_HZ_JOBBING_PRINTER | Jobbing Printer | REG 580 | Punchcutting | - | +2 commerce (yield) +2 gold | obsolete at Hot Metal Typesetting -> Composing Room |
| BUILDING_HZ_IMPRIMERIE_ROYALE | Imprimerie Royale | WW 3480 | Punchcutting | pop 6, PrereqOr Bench / Type Design Studio | +4 research +6 culture (doubling), Bench and Type Design Studio +1 culture each (GBEC), Great Artist 2, tourism 2, education 6 | - |
| BUILDING_HZ_SHAKESPEARE_FIRST_FOLIO | Shakespeare First Folio | WW 3480 | Punchcutting | pop 6, PrereqOr Jobbing Printer / Composing Room | +8 culture (doubling), +2 happiness, Great Artist 2, tourism 4 | - |
| BUILDING_HZ_STEREOTYPE_FOUNDRY | Stereotype Foundry | REG 870 | Hot Metal Typesetting (99, 70) | - | +2 production +3 research, +25 pct production of BUILDING_FACTORY_NEWSPAPERS, education 5, air pollution 1 | - |
| BUILDING_HZ_COMPOSING_ROOM | Composing Room | REG 870 | Hot Metal Typesetting | - | +2 production +3 culture, air pollution 1 | from Jobbing Printer; never obsolete (capstone prerequisite) |
| BUILDING_HZ_MATRIX_WORKS | Matrix Works | REG 870 | Hot Metal Typesetting | - | +3 production +3 gold, air pollution 2 | from Type Foundry |
| BUILDING_HZ_CAPSTONE_TYPE | National Printing Office | NW (capstone) 1740 | Hot Metal Typesetting | PrereqAmountBuildings 2 Specimen Room + 2 Composing Room, bForceNoPrereqScaling | GBEC Specimen Room +1 culture, Composing Room +1 gold, Matrix Works +1 gold; +1 research +1 culture | - |
| BUILDING_HZ_FILMSETTING_BUREAU | Filmsetting Bureau | REG 1685 | Phototypesetting (124, 85) | - | +2 gold +2 culture, +10 pct gold | obsolete at TECH_HZ_HYPERTEXT -> Font Foundry (see 3) |
| BUILDING_HZ_TYPE_DESIGN_STUDIO | Type Design Studio | REG 1685 | Phototypesetting | - | +1 research +5 culture, Great Artist 1, education 5 | from Punchcutter's Bench |
| BUILDING_HZ_FONT_FOUNDRY | Font Foundry | REG 1685 | Digital Typography (125, 85) | - | +4 gold +2 culture, +10 pct culture | from Filmsetting Bureau |

Technologies (texts only; rows are the plan's): TECH_HZ_PUNCHCUTTING, TECH_HZ_HOT_METAL_TYPESETTING, TECH_HZ_PHOTOTYPESETTING,
TECH_HZ_DIGITAL_TYPOGRAPHY - advisor, flavours, no tech effects (all four empty), pedia, quote, strategy, icon.

## 2. Numbers

- iCost = house rule at the plan cost_col (cost_r14.py): Renaissance 580 / WW 3480; Industrial 870 / NW 1740; Atomic 1685.
- World Wonders (Renaissance target 4.07 x 3.48 = 14.2, cap about 22.7): Imprimerie Royale 20.7 (1.46 x), First Folio 16.3 (1.15 x).
  Both on Punchcutting as the plan has them (PRIMER 4.3 "one wonder per tech" not kept - the thread has one Renaissance
  technology; dates 1640 and 1623 lie in its era, so decision 12's re-home does not apply).
- Capstone: 1.5 x 5.63 x 1740 / 1000 = 14.7; value 14.8 (rule exactly). Prerequisites Specimen Room and Composing Room never
  obsolete (an obsolete prerequisite is waived, PRIMER 4.2). No FreePromoTypes, no Python (round 14).
- Empire-wide effects: only GlobalBuildingExtraCommerces on the batch's own buildings (the RK form); no food, no population.
- Ordinary buildings: 4-6 yield points each, in the range of RK's ordinary buildings of the same eras.

## 3. Decisions and deviations

- Filmsetting Bureau obsoletes at TECH_HZ_HYPERTEXT (live col 122, cost_col 87) instead of Digital Typography: Phototypesetting
  and Digital Typography share cost_col 85, and the validator refuses an ObsoleteTech that is not later. Hypertext requires
  Digital Typography after the weave (plan), so the Font Foundry is always available when the bureau retires.
- Chains: within the thread only (Bench -> Type Design Studio, Type Foundry -> Matrix Works, Jobbing Printer -> Composing Room,
  Filmsetting Bureau -> Font Foundry). Wonder gates list the whole chain in PrereqOrBuildings. No chain to a live building.
- Cross-batch: none (only live Types and this batch's own Types are named).

## 4. Sources (fetched 2026-12-05; files in `_work\src`)

- Punchcutting: https://en.wikipedia.org/wiki/Punchcutting (process, counterpunch, smoke proof, type metal expands, about one
  punch a day, Bessemer 12 weeks for 61 punches 1818, Caslon locked room, Garamond, Benton pantograph 1880s, Imprimerie
  nationale punchcutters today; Fournier quote "a man could hardly be found to cut the JJ consonants...").
- Type foundry: https://en.wikipedia.org/wiki/Type_foundry (sold metal and wood type, matrices for line-casting machines).
- William Caslon: https://en.wikipedia.org/wiki/William_Caslon (1692/93-1766, gun locks, specimen sheet 1734, specimen book 1763,
  English national style). Claude Garamond: https://en.wikipedia.org/wiki/Claude_Garamond (one of the first independent
  punchcutters; Grecs du roi punches owned by the French state). Francesco Griffo: https://en.wikipedia.org/wiki/Francesco_Griffo
  (Bologna; Aldus; first italic).
- Linotype: https://en.wikipedia.org/wiki/Linotype_machine (1886 with Clephane; New York Tribune July 1886; 90 keys; slug;
  distribution bar; paper tape). Monotype: https://en.wikipedia.org/wiki/Monotype_machine, https://en.wikipedia.org/wiki/Tolbert_Lanston
  (patent 1887; keyboard + caster by paper ribbon; single types). Hot metal typesetting: https://en.wikipedia.org/wiki/Hot_metal_typesetting.
- Stereotype: https://en.wikipedia.org/wiki/Stereotype_(printing) (Ged 1725 plaster; papier-mache flong; curved plates for
  rotary presses; general for books after 1850). Matrix: https://en.wikipedia.org/wiki/Matrix_(printing).
- Jobbing printer: https://en.wikipedia.org/wiki/Letterpress_printing (platen jobbing presses, hinged platen, mechanised
  jobbing presses with one operator, ephemera). "Job printing" has no page; the list of jobbing work is generic.
- Phototypesetting: https://en.wikipedia.org/wiki/Phototypesetting (film negative, lens, photographic paper, chemical baths,
  paste-up; 1949 Photon Corporation on the Lumitype of Higonnet and Moyroud; book 1953, newspaper 1954; Linofilm,
  Monophoto; CRT Linotron 1010 1966; ZIP 200 for MEDLARS).
- Digital: https://en.wikipedia.org/wiki/Computer_font (bitmap, outline, Bezier); https://en.wikipedia.org/wiki/Metafont (work
  from 1977, first version 1979, companion to TeX); https://en.wikipedia.org/wiki/PostScript (1982-84, lines and cubic
  Bezier curves, desktop publishing); https://en.wikipedia.org/wiki/Digital_typography (redirects to Typography: hundreds
  of thousands of typefaces).
- Imprimerie Royale: https://en.wikipedia.org/wiki/Imprimerie_nationale (1640 Louis XIII advised by Richelieu, in the Louvre;
  left 1792; oriental compositors 1813; punch collection), https://en.wikipedia.org/wiki/Romain_du_roi (from 1692, grid,
  Grandjean, Medailles..., influence on Fournier and Baskerville).
- First Folio: https://en.wikipedia.org/wiki/First_Folio (1623; 36 plays; 18 not printed before; Heminges and Condell; Jaggard
  blind, son Isaac; Feb 1622 - Nov 1623; five compositors; about 750 copies, 235 survive; Folger 82).
- National Printing Office: Imprimerie nationale (above); https://en.wikipedia.org/wiki/United_States_Government_Publishing_Office
  (June 1860; 4 March 1861, 350 employees; 8,500 in 1972; publications of Congress, courts, executive; passports);
  https://en.wikipedia.org/wiki/Beatrice_Warde (broadside "This is a Printing Office", bronze at the GPO entrance).
- Quotes: Fournier (Punchcutting page, citing Mosley 1965); Beatrice Warde, title "Printing Should Be Invisible", address of
  7 October 1930 (Beatrice Warde page); McLuhan, The Gutenberg Galaxy 1962 (https://en.wikiquote.org/wiki/Marshall_McLuhan);
  Steve Jobs, Stanford commencement 12 June 2005 (https://en.wikiquote.org/wiki/Steve_Jobs).

## 5. Unsure / for the coordinator

- The Fournier line is quoted second-hand (Wikipedia citing Mosley's introduction); the exact work of Fournier is not named
  in the text - the quote names only the author. A reviewer with Mosley 1965 could add the title.
- Two World Wonders on one technology (plan's placement); move the Folio to Hot Metal Typesetting if the coordinator prefers
  PRIMER 4.3's one-wonder-per-tech (it would be priced at 5220 and need more effect).
- Wonder dates checked: Imprimerie Royale 1640 (founded), First Folio 1623 - both as the plan says.
