# JE - "the Desk" (round 14, Part I thread; author r14-th5, 2026-12-05)

Generator `_work\gen_je.py` (+ `emit_th5.py`, the writer shared by JE JN JU); own verifier `_work\verify_th5.py JE`;
fetch helpers `_work\fetch.py`, `g.py`; fetched source texts in `_work\src\` (first line of each = its URL).
Written: `Modules\Horizons\Horizons_JE_CIV4BuildingInfos.xml`, `XML\GameText\Modules\Horizons\Horizons_JE_CIV4GameText.xml`,
`techs_JE.tsv` (batch root, as the model RK), `_work\art_JE.tsv` (17 icons + 3 splashes), `_work\table_je.md`.

## 1. The list (every name claimed for JE with `names_r14.py --mine JE`; `--batch JE`: 0 clashes)

Technologies (plan rows, unchanged): Document Copying (Renaissance, col 79, cost_col 60) > Vertical Filing (Industrial,
col 99, cost_col 70) > Office Management (Atomic, col 124, cost_col 85) > Telework (Atomic, col 125, cost_col 85).
No technology effect (all four `effects` empty).

| Type | name | kind | tech | iCost | gates | effect | chain |
|---|---|---|---|---|---|---|---|
| BUILDING_HZ_SCRIVENERS_OFFICE | Scrivener's Office | REG | Document Copying | 580 | Courthouse in city | +3 gold, +10 percent trade route yield | replaced by Clerical Office |
| BUILDING_HZ_COPYING_ROOM | Copying Room | REG | Document Copying | 580 | - | -5 percent maintenance, crime -4 | replaced by Duplicating Room |
| BUILDING_HZ_STATIONERS_SHOP | Stationer's Shop | REG | Document Copying | 580 | Paper (continuous) | +1 commerce, +2 gold, +1 culture | capstone prerequisite |
| BUILDING_HZ_SOMERSET_HOUSE | Somerset House | WW | Document Copying | 3480 | pop 8, Copying Room or Duplicating Room | +6 gold, +10 percent gold, +4 culture (doubles), +1 happy, -15 percent maintenance, Great Statesman 2, tourism 2 | - |
| BUILDING_HZ_CLERICAL_OFFICE | Clerical Office | REG | Vertical Filing | 870 | Scrivener's Office | +3 gold, +10 percent gold, 1 Merchant slot | from Scrivener's; replaced by Office Tower |
| BUILDING_HZ_FILING_REGISTRY | Filing Registry | REG | Vertical Filing | 870 | Courthouse in city | -5 percent maintenance, +3 research, crime -3, education 2 | replaced by Records Centre |
| BUILDING_HZ_DUPLICATING_ROOM | Duplicating Room | REG | Vertical Filing | 870 | Copying Room | -8 percent maintenance, crime -5, education 3 | from Copying Room |
| BUILDING_HZ_LARKIN_ADMINISTRATION_BUILDING | Larkin Administration Building | WW | Vertical Filing | 5220 | pop 10, Clerical Office or Office Tower | +6 gold, +2 research, +10 percent gold, every Clerical Office and Office Tower +2 gold, Great Merchant 2, tourism 2 | - |
| BUILDING_HZ_STENOGRAPHERS_BUREAU | Stenographers' Bureau | REG | Office Management | 1685 | - | +3 commerce, +2 gold, +1 happy, 1 Merchant slot | capstone prerequisite |
| BUILDING_HZ_OFFICE_TOWER | Office Tower | REG | Office Management | 1685 | power, Clerical Office | +4 gold, +15 percent gold, +5 percent commerce | from Clerical Office |
| BUILDING_HZ_RECORDS_CENTRE | Records Centre | REG | Office Management | 1685 | Filing Registry | -10 percent maintenance, +4 research, crime -4, education 3 | from Filing Registry |
| BUILDING_HZ_CAPSTONE_DESK | Central Records Office | NW (capstone) | Office Management | 3370 | 2 Stationer's Shops + 2 Stenographers' Bureaus, `bForceNoPrereqScaling` | every Stationer's Shop, Stenographers' Bureau, Office Tower +1 gold; every Records Centre +1 research; +2 gold, +3 research, -10 percent maintenance, education 4 | - |
| BUILDING_HZ_TELEWORK_HUB | Telework Hub | REG | Telework | 1685 | power | +4 commerce, +2 gold, +1 happy, air pollution -6 | - |

## 2. Numbers and decisions

- Prices: `cost_r14.py check` 13 ok, 0 PRICE / WEAK. Somerset House value 17.4 vs Renaissance median 14.2 (1.23 x);
  Larkin 35.0 vs Industrial 29.4 (1.19 x); capstone 27.3 vs 1.5 x 5.24 x 3370 / 1000 = 26.5 (1.03 x, the rule exactly;
  no wonder among its prerequisites, so the investment is its own iCost).
- No empire-wide effect except the capstone's / Larkin's `GlobalBuildingExtraCommerces` on the thread's own buildings
  (the round-11 capstone form, RK); no food, no population.
- **Chains** (plan "obsoletes into / upgrades from"): written as `ReplacementBuildings` on the older building and the
  older building in the newer one's `PrereqOrBuildings` (the newer one is built ON the older; the older is then
  switched off). NO `ObsoleteTech` / `ObsoletesToBuilding`: nothing of this thread retires by technology, so no XR core
  target applies and no successor is handed out free. Whatever requires a chain member lists the rest of the chain
  (Somerset House: Copying Room or Duplicating Room; Larkin: Clerical Office or Office Tower). Capstone prerequisites
  are the two never-replaced, never-obsolete buildings (Stationer's Shop, Stenographers' Bureau) - PRIMER 4.2.
- Plan effect phrases changed (intent kept): Duplicating Room "cheaper administration buildings" -> lower maintenance,
  less crime, education (no `BuildingProductionModifiers` list to keep alive across eras); Scrivener's Office "+trade"
  = +10 percent trade route yield; Stenographers' Bureau "work for women" = +1 happy and a Merchant slot.
- Wonder dates vs thread techs (decision 12): Somerset House 1776 on a Renaissance tech, Larkin 1906 on an Industrial
  tech - neither more than one era early; both stay on their thread techs.
- Live Types used: BUILDING_COURTHOUSE (never obsolete), BONUS_PAPER, SPECIALIST_MERCHANT, UNIT_MERCHANT,
  UNIT_GREAT_STATESMAN, PROPERTY_CRIME / EDUCATION / TOURISM / AIR_POLLUTION. No other batch's new Type.

## 3. Sources (fetched 2026-12-05; Wikipedia plain extracts in `_work\src\`)

- Watt's copying method, 1779 experiments, patent 1,244 accepted 14 Feb 1780, James Watt and Co. with Boulton and Keir,
  used into the 20th century; linked pens before: en.wikipedia.org/wiki/James_Watt ("Copying machine").
- Stationers 1403 guild by St Paul's, charter 4 May 1557, register / "right to copy", Statute of Anne:
  en.wikipedia.org/wiki/Worshipful_Company_of_Stationers_and_Newspaper_Makers.
- Scriveners (Middle Ages, notarial work, scrivener notaries, secretary hand / court hand, public writers in France):
  en.wikipedia.org/wiki/Scrivener.
- Carbon paper (Turri 1801, Ralph Wedgwood patent 1806): en.wikipedia.org/wiki/Carbon_paper.
- Somerset House (Crown Lands Act 1775, list of offices, Chambers, courtyard 300 x 200 ft, river front 500 ft, begun 1776,
  complete 1801 at 462,323 pounds, vaults for documents, Navy Board 1789, Royal Academy / Royal Society / Antiquaries):
  en.wikipedia.org/wiki/Somerset_House. NOTE: the plan's "the first great purpose-built block of public offices" is
  softened - the Old Admiralty (1726) is called the first purpose-built office building in Britain
  (en.wikipedia.org/wiki/Office); the text says "one of the first great buildings designed from the start as
  government offices".
- Filing: pigeonholes / spikes / box, bellows, flat files; vertical file origin disputed; Library Bureau founded 1876,
  catalogue 1900, patent filed 1902, pamphlet 1903: en.wikipedia.org/wiki/Filing_cabinet,
  en.wikipedia.org/wiki/Vertical_file (its "1892 / 1893 Chicago World's Fair" claim is called erroneous by the
  filing-cabinet article, so it is NOT used). Index card, Linnaeus mid-1760s: en.wikipedia.org/wiki/Index_card.
- Clerks for banking, rail, insurance; Old Admiralty 1726; Brunswick Building Liverpool 1841; glass atriums by the end of
  the 19th century: en.wikipedia.org/wiki/Office.
- Larkin (Larkin Soap Company 1875, mail order, Darwin D. Martin secretary, Wright plans 1903-04, completed 1906, first
  commercial design, light court(s), about 1,800 workers, largely female staff, cards in storage cabinets, central air
  conditioning, built-in furniture, wall-hung toilets, mail from states east of the Mississippi, sold for back taxes,
  demolished 1950, remains used as fill): en.wikipedia.org/wiki/Larkin_Administration_Building.
- Mimeograph (Edison US patent 180,857 of 8 Aug 1876, electric pen + flatbed press; A. B. Dick 1887 "mimeograph",
  Chicago; drum machines by 1900; typewriter stencils; photocopying displaced it from the late 1960s):
  en.wikipedia.org/wiki/Mimeograph.
- Pitman 1837, thick / thin strokes, vowel positions: en.wikipedia.org/wiki/Pitman_shorthand; typing pool:
  en.wikipedia.org/wiki/Secretarial_pool.
- Scientific management / Taylor: en.wikipedia.org/wiki/Scientific_management; Leffingwell (born 1876, stenographer,
  books 1918 / 1925, National Office Management Association): en.wikipedia.org/wiki/William_Henry_Leffingwell. The
  plan's "Leffingwell (1917)" is not in that article's book list - the text names the 1918 and 1925 books instead.
- Office landscape (Quickborner 1958, Wolfgang and Eberhard Schnelle, near Hamburg, screens and potted plants, desk
  clusters by work paths, cubicles by the mid-1970s): en.wikipedia.org/wiki/Office_landscape.
- Skyscraper (Home Insurance Building, Chicago 1885, 10 storeys; Sullivan's essay 1896; curtain walls):
  en.wikipedia.org/wiki/Skyscraper.
- Records management (life cycle, inactive records, retention schedule): en.wikipedia.org/wiki/Records_management;
  microfilm (commercial use 1920s, 800 broadsheet pages per 35 mm roll): en.wikipedia.org/wiki/Microform.
- Public Record Office (Act of 1838, Master of the Rolls, Rolls Chapel on Chancery Lane, Pennethorne repository
  1851-58, public access only from 1852, merged 2003): en.wikipedia.org/wiki/Public_Record_Office.
- Telework (satellite offices + terminals on telephone lines early 1970s; terms coined 1973; COVID-19 2020; the 93
  percent workplace-closure estimate): en.wikipedia.org/wiki/Remote_work. The coiner (born 1932) may be living: he is
  NOT named (PRIMER 5). Coworking began in San Francisco in 2005: en.wikipedia.org/wiki/Coworking (its founder, living,
  not named).

## 4. Quotations (techs_JE.tsv column quote_source)

| tech | quotation | check |
|---|---|---|
| Document Copying | "At first Bartleby did an extraordinary quantity of writing. As if long famishing for something to copy, he seemed to gorge himself on my documents." - Melville 1853 | review r14-rev-t4: replaces the Watt patent title (full title not checkable); verbatim in Gutenberg ebook 11231 |
| Vertical Filing | "...he had adopted a system of docketing all paragraphs concerning men and things, so that it was difficult to name a subject or a person on which he could not at once furnish information." - Conan Doyle 1891 | review r14-rev-t4: verbatim in Gutenberg ebook 1661 (Taylor moved to Office Management) |
| Office Management | "In the past the man has been first; in the future the system must be first." - Taylor 1911 | review r14-rev-t4: replaces the second-hand Parkinson line; verbatim in Gutenberg ebook 6435 |
| Telework | "The room, though it contained nothing, was in touch with all that she cared for in the world." - Forster 1909 | verbatim in the Wikisource transcription, chapter I (checked by the reviewer) |

## 5. Checks (last run 2026-12-05)

- `validate_r14.py ...\staging\JE`: ERRORS 0, WARNINGS 0 after the Somerset House pedia trim (was 1 R11-WORDS).
- `cost_r14.py check ...\staging\JE`: 13 ok, 0 PRICE / WEAK.
- `names_r14.py --batch JE`: 0 clashes.
- `verify_th5.py JE`: every plan row present (13 buildings, 4 techs with four texts and a techs_JE.tsv row), every home a
  planned tech at column 79-125, chains consistent, capstone prerequisites never replaced, 0 findings.

## 6. Doubts / for the coordinator

- Somerset House is dated 1776 (begun) on Document Copying, whose anchor is Watt's press of 1780: consistent.
- The Telework Hub's "-traffic unhealthiness" is written as AIR_POLLUTION -6 (a property reduction), the nearest live
  mechanism; there is no traffic property.
