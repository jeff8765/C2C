# Batch NX - "the Index" (round 14 thread: information science) - notes

Author r14-th7, 2026-12-05. Generator `_work\gen_nx.py` (+ `emit_nx.py`), own checks `_work\verify_nx.py`. Plan: section NX of
`content\r14\CONTENT_PLAN_R14.md`, rows NX of `plan\techs_r14.tsv` / `plan\thread_buildings_r14.tsv`. All 13 names claimed
for NX with `names_r14.py --mine NX` (free; `--batch NX`: 0 clashes).

## 1. The list

| # | technology (era, column, cost_col) | items |
|---|---|---|
| 1 | TECH_HZ_DECIMAL_CLASSIFICATION Decimal Classification (Atomic, 123, 85) | REG Card Catalogue Hall, Classified Reading Room, Bibliographic Institute, Library School, Abstracting Service; WW Index Medicus |
| 2 | TECH_HZ_INFORMATION_RETRIEVAL Information Retrieval (Atomic, 124, 85) | REG Documentation Centre, Citation Index Office, Online Catalogue Centre; WW National Union Catalog; capstone NW National Bibliographic Centre (BUILDING_HZ_CAPSTONE_INDEX) |
| 3 | TECH_HZ_LINKED_DATA Linked Data (Information, 133, 90) | REG Linked Data Registry, Knowledge Graph Institute |

| building | Type | effect | gates | chain |
|---|---|---|---|---|
| Card Catalogue Hall | BUILDING_HZ_CARD_CATALOGUE_HALL | +4 research, +1 culture, education 3 | Library | replaced by Online Catalogue Centre |
| Classified Reading Room | BUILDING_HZ_CLASSIFIED_READING_ROOM | +3 research, +1 culture, +1 happy, education 6 | Library | - (capstone prerequisite) |
| Bibliographic Institute | BUILDING_HZ_BIBLIOGRAPHIC_INSTITUTE | +4 research, +2 culture, education 3 | Library | replaced by Documentation Centre |
| Library School | BUILDING_HZ_LIBRARY_SCHOOL | +2 research, +1 culture, Scientist slot, education 6 | Library | - (capstone prerequisite) |
| Abstracting Service | BUILDING_HZ_ABSTRACTING_SERVICE | +2 research, +5 percent research, education 2 | Library | replaced by Citation Index Office |
| Index Medicus (WW) | BUILDING_HZ_INDEX_MEDICUS | +3 health, +12 research, +10 percent research, Hospital / Medical Clinic +2 research each, Great Doctor 2, education 8 | pop 10, Abstracting Service or Citation Index Office | - |
| Documentation Centre | BUILDING_HZ_DOCUMENTATION_CENTRE | +2 production, +6 research, +2 culture, education 4 | Library | replaces Bibliographic Institute |
| Citation Index Office | BUILDING_HZ_CITATION_INDEX_OFFICE | +4 research, +10 percent research, Great Scientist 1, education 3 | Library | replaces Abstracting Service |
| Online Catalogue Centre | BUILDING_HZ_ONLINE_CATALOGUE_CENTRE | +6 research, +1 culture, -10 percent maintenance, education 4 | power, Library | replaces Card Catalogue Hall |
| National Union Catalog (WW) | BUILDING_HZ_NATIONAL_UNION_CATALOG | +14 research, +4 culture, +10 percent research, Library / Online Catalogue Centre +2 research each, Great Scientist 2, education 10 | pop 12, Card Catalogue Hall or Online Catalogue Centre | - |
| National Bibliographic Centre (capstone) | BUILDING_HZ_CAPSTONE_INDEX | +6 research, +3 culture, Reading Room / Library School / Documentation Centre +1 research each, education 8 | 2 Classified Reading Rooms + 2 Library Schools, bForceNoPrereqScaling | - |
| Linked Data Registry | BUILDING_HZ_LINKED_DATA_REGISTRY | +3 gold, +2 research, +10 percent research, education 3 | power | - |
| Knowledge Graph Institute | BUILDING_HZ_KNOWLEDGE_GRAPH_INSTITUTE | +7 research, +3 culture, education 4 | power, Library | - |

## 2. Decisions

- **Chains** are upgrades by `ReplacementBuildings` only (no `ObsoleteTech`): the two technologies are one column apart, so an
  obsolescence would kill the first building almost at once. Every successor holds at least all of its predecessor's effects
  (a replaced building yields nothing). Gates that name a replaceable building list the replacement too (`PrereqOrBuildings`);
  the capstone's prerequisites (Reading Room, Library School) are never replaced or obsolete (PRIMER 4.2).
- **Live anchor**: every building needs a Library (`BUILDING_LIBRARY`, live, never obsolete, no replacement - checked in
  `Regular_CIV4BuildingInfos.xml` and the XR merge). Index Medicus names `BUILDING_HOSPITAL` and `BUILDING_MEDICAL_CLINIC`
  (alive through Atomic and Information; both replaced only at Picotechnology).
- **Plan effects changed**: Library School "cheaper libraries" has no building tag in BuildingInfo (no building production
  modifier in the schema) - it gives a Scientist slot and education instead. Everything else follows the plan's phrases.
- **Wonder dates**: Index Medicus (1879, Industrial) sits one era before its Atomic technology - allowed by DECISIONS_R14 12
  (only "more than one era" is re-homed). National Union Catalog (1968-1981) fits Atomic.
- **No empire-wide strong effect**: the wonders' reach is `GlobalBuildingExtraCommerces` on named buildings (+2 research), the
  form of round 11's Glass Hut / Solar Furnace (RK); no global health, happiness or percent modifiers.
- Decision 19 (no living person in texts): the Linked Data quote by Tim Berners-Lee was replaced by Vannevar Bush (1945)
  and the two mentions of his name became "the Web's inventor" / "the linked data principles of 2006".
- Capstone below the inclusive bar of DECISIONS_R14 23/25 (counting copies 0.36): left for the one capstone pass, as decision 23 says.

## 3. Numbers (`cost_r14.py check`: 0 PRICE / WEAK)

Atomic cost_col 85: REG 1685, NW 3370, WW 10110; Information cost_col 90: REG 2105. World Wonder target 5.24 x 10.11 = 53.0
(cap about 1.6 x = 85): Index Medicus 63.5 (1.20 x), National Union Catalog 56.5 (1.07 x). Capstone 1.5 x 5.24 x 3370 = 26.5:
28.4 (1.07 x; its prerequisites are ordinary buildings, so the investment is its own cost - `cost_r14.py` definition).

## 4. Sources (fetched 2026-12-05; Wikipedia via the MediaWiki API plain-text extract, copies in the author's scratchpad)

| claim | source |
|---|---|
| Dewey 1873 at Amherst, pamphlet 1876, relative location / index, ten classes x ten divisions x ten sections, 2nd ed. 1885, 200,000 libraries in 135+ countries (2009) | en.wikipedia.org "Dewey Decimal Classification" |
| Dewey quote (tech quote, verbatim) | Melvil Dewey, A Classification and Subject Index ... (1876), preface; gutenberg.org/cache/epub/12513/pg12513.txt |
| Otlet and La Fontaine, RBU 1895, 400,000 entries end 1895, later 15+ million, 1896 fee-based postal query service, Traite de documentation 1934, FID, Mundaneum | en.wikipedia.org "Paul Otlet"; "Universal Decimal Classification" (UDC first edition 1905, permission from Dewey, Mundaneum in Mons) |
| Columbia School of Library Economy 1887 (first library school), Albany 1889, back at Columbia 1926, master's degrees from 1948, closed 1992 | en.wikipedia.org "Columbia University School of Library Service" |
| Index Medicus: Billings, Surgeon General's library, January 1879, Fletcher, monthly to 1926, gap 1899-1902, suspended 1933-36, AMA from 1927, NLM 1960-2004, MeSH, MEDLARS, last issue December 2004, 125 years | en.wikipedia.org "Index Medicus" |
| National Union Catalog: LC union catalogue 1901, 11 million cards, pre-1956 set compiled 1968-1981 by Mansell, about five 600-page volumes a month, 754 volumes, 528,000+ pages, about 40 m of shelf, three tons | en.wikipedia.org "National Union Catalog" |
| Mooers coined "information retrieval" March 1950, Zatocoding, Mooers's law 1959 (tech quote; wording as Wikipedia quotes it - original American Documentation 11 (1960) not seen; publication data from ideals.illinois.edu/items/967 via search) | en.wikipedia.org "Calvin Mooers" |
| Bush 1945, Salton's group at Cornell 1960s, large retrieval systems early 1970s | en.wikipedia.org "Information retrieval" |
| Cranfield: Cleverdon, College of Aeronautics, NSF funding, results 1962, debate, testbed | en.wikipedia.org "Cranfield experiments" |
| Science Citation Index, Garfield, ISI, 1964 | en.wikipedia.org "Science Citation Index" |
| LC printed cards from October 1901; last card 1997 | loc.gov/loc/lcib/0112/cds.html; blogs.loc.gov (search results 2026-12-05) |
| Chemical Abstracts: ACS abstracts in JACS from 1897, first issue January 1907, William A. Noyes editor, under 12,000 / 15,000 abstracts first year (text says "more than ten thousand") | acs.org landmarks "Chemical Abstracts Service", cas.org/about/cas-history, en.wikipedia.org "William A. Noyes" (search results) |
| Online catalogues: Ohio University first online cataloguing 1971; Ohio State 1975, Dallas Public Library 1978 | ohio.edu "University Libraries' Extraordinary Legacy"; en.wikipedia.org "Online public access catalog"; isko.org/cyclo/opac (search results) |
| Deutsche Buecherei founded 3 October 1912 (Saxony + Boersenverein), collects from 1913; BNB issue 1 on 4 January 1950 with 25 entries, weekly | dnb.de history pages; bl.uk "75 Years of the BNB", en.wikipedia.org "British National Bibliography" (search results) |
| Linked data: design note 2006, four principles | en.wikipedia.org "Linked data"; w3.org/DesignIssues/LinkedData.html (dated 2006-07-27) |
| Linked Data tech quote, verbatim (section 8) | Vannevar Bush, "As We May Think", The Atlantic Monthly, July 1945; text at w3.org/History/1945/vbush/vbush.txt |
| Gene Ontology 1998, fly / mouse / yeast consortium, 44,945 terms (July 2019) | en.wikipedia.org "Gene Ontology" |

Texts that state no checkable fact (the building descriptions of how a card file, reading room, registry or knowledge graph
works) are general descriptions; no date or number in them is unsourced.

## 5. Doubts / for the coordinator

- Review r14-rev-t4: the Information Retrieval quote is now Samuel Johnson (1775) in Boswell's Life of Johnson, verbatim in Gutenberg ebook 1564; the old note follows. The Mooers quote's wording comes from Wikipedia, not from the 1960 journal page (paywalled). If a reviewer can see the
  original, check it; otherwise keep (the wording is the standard citation of the law).
- None of the plan's rows needed changing; no tech row is questioned.
