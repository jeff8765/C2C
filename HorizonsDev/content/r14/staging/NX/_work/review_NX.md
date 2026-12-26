# Review of batch NX (the Index) - r14-rev-t4, 2026-12-05

Generator backup before the review: `_work\gen_nx.py.pre-review.bak`.

## 1. Rebuild and re-check
- Before: `ERRORS: 0  WARNINGS: 0`, 0 clashes, 0 PRICE / WEAK, 1 CAPSTONE-LOW (inclusive 0.54); verify_nx 0 FAIL.
- After: the same. Index Medicus value 63.5 -> 75.5 (1.42 x the World Wonder bar, under the 1.6 cap) - see 5.

## 2. Against the plan
- Techs = the 3 plan rows (Decimal Classification 123, Information Retrieval 124, Linked Data 133); the generator reads
  the plan and refuses a mismatch. 13 plan buildings. Index Medicus (1879) one era before its Atomic tech - allowed
  (decision 12); National Union Catalog (1968-81) Atomic. Capstone "National Bibliographic Centre" is a kind of
  institution (Deutsche Buecherei 1912, BNB 1950 as examples) on Information Retrieval: decision 26, stays.

## 3. Facts (fetched by the reviewer)
- Confirmed: Otlet RBU 400,000 by end 1895, later 15 million+, postal service 1896; Columbia 1887 first library school,
  Albany 1889, back 1926, master's from 1948, closed 1992; NUC 1901, 1968-1981, 754 volumes, 528,000+ pages, 40 m,
  three tons, Mansell; OPAC Ohio State 1975, Dallas 1978; Deutsche Buecherei 3 October 1912 (founded by the
  Boersenverein, the city and Saxony - the text names two of the three, not wrong); Index Medicus 1879, monthly to 1926,
  gap 1899-1902.
- FIXED: Index Medicus pedia put the Depression gap inside the monthly run "until 1926"; Wikipedia: suspended 1933-1936,
  under the AMA (from 1927). Now "The American Medical Association published it from 1927, with a pause from 1933 to 1936
  in the Depression".
- No living person named (the Web's inventor unnamed; Garfield d. 2017, Salton, Cleverdon, Mooers dead).

## 4. Quotes
- Decimal Classification: Dewey 1876 preface - verbatim in Gutenberg 12513 (re-checked). OK.
- Information Retrieval: Mooers's law was Wikipedia wording; the 1960 journal and the 1996 Bulletin reprint (Wiley,
  asis.org) both refused the fetch (403). REPLACED by Samuel Johnson, April 1775, in Boswell's Life of Johnson (1791),
  verbatim in Gutenberg 1564: "Knowledge is of two kinds. We know a subject ourselves, or we know where we can find
  information upon it." notes_NX.md marked.
- Linked Data: Bush, As We May Think (1945), section 8 - verbatim at w3.org (re-checked). OK.
- Cross-batch: JE's Vertical Filing had received (from this reviewer) a second Dewey 1876 line; moved to Conan Doyle so
  the round quotes Dewey's preface once.

## 5. Engine sense, balance
- Three chains by `ReplacementBuildings` only (no ObsoleteTech; decision 26 met); each successor holds all of its
  predecessor's effects. Wonder gates name both chain members. Capstone prerequisites never replaced. Live anchor
  BUILDING_LIBRARY never replaced.
- FIXED: Index Medicus gave +2 research to Hospitals and Medical Clinics, which go obsolete into the Healthcare
  Megacomplex at Picotechnology - its reach would vanish late. The Megacomplex is now in the list (summary / strategy
  updated). The price model counts the third type as extra value (75.5); in play only one of the three works at a time.
- Research-heavy ordinary buildings (+4 to +7 research for 1685-2105 hammers) - in line with the era's live research
  buildings; no food; Earth only. Capstone strength not touched.

## 6. Art
- 19 rows, silhouettes distinct (drawer cabinet, reading table, card wall, doorway, volume, terminal, folio row...). The
  capstone's "seal-like plaque" is generic (no real body's seal) - kept. No flags.

## Open
- Capstone counting-copies ratio - the capstone pass.


## Capstone pass (r14-th7, 2026-12-06; DECISIONS_R14 23 / 25)

Through `_work\gen_nx.py` only (the capstone's own effects; gate, home, Type, name, texts' facts and art ids unchanged; strategy text states no numbers and is unchanged). Checks after the change: generator, `names_r14.py --batch` 0 clashes, `validate_r14.py` ERRORS: 0 WARNINGS: 0, `cost_r14.py check` 0 PRICE / WEAK, `verify_nx.py` 0 FAIL.

- Ratio: 3370 + 2 x 1685 + 2 x 1685 = 10110, bar 79.5: ratio 0.36 -> 1.08 (value 28.4 -> 86.0).
- Changed: Classified Reading Room +1 -> +4 research and new +1 culture, Library School / Documentation Centre +1 -> +4 research; flat +6 research +3 culture, education 8 unchanged.
