# Review of batch JE (the Desk) - r14-rev-t4, 2026-12-05

Generator backup before the review: `_work\gen_je.py.pre-review.bak`.

## 1. Rebuild and re-check
- Before (author's notes and first rebuild): `ERRORS: 0  WARNINGS: 0`, 0 clashes, 0 PRICE / WEAK, 1 CAPSTONE-LOW
  (inclusive 0.62); `verify_th5.py JE` 0 findings.
- After: the same.

## 2. Against the plan
- Techs = the 4 plan rows (Document Copying 79, Vertical Filing 99, Office Management 124, Telework 125; all >= 40,
  none `bGlobal`). 13 plan buildings present (verify_th5). Somerset House (1776) on a Renaissance tech and Larkin
  (1906) on an Industrial tech: in their era. Capstone "Central Records Office" is named for a kind of office (the
  pedia tells the Public Record Office as an example) on Office Management: decision 26, stays.

## 3. Facts (the author's saved copies, re-read with whitespace normalised; de.wikipedia fetched by the reviewer)
- Confirmed: Somerset House act 1775, courtyard 300 x 200 ft, six-storey blocks, river front 500 ft, Navy Board 1789,
  complete 1801 at 462,323 pounds, vaults, the learned societies; Larkin 1875, 1903-04, completed 1906, about 1,800
  workers, largely female staff, east of the Mississippi, air conditioning, wall-hung toilets, back taxes, 1950.
- FIXED (decision 19): the Office Management pedia named Wolfgang and Eberhard Schnelle and their firm. Eberhard died
  1997, but no death date for Wolfgang was found, and the "Quickborner Team" is a living consultancy: now "two
  brothers who ran a planning firm near Hamburg". The 1973 coiner of "telework" and the coworking founder were
  already unnamed.
- Larkin "around a great light court" -> "around tall light courts" (the source: interiors grouped around two light
  courts).

## 4. Quotes (three of four replaced or moved)
- Document Copying: "A new method of copying letters." was the patent TITLE as Wikipedia gives it; the full title in
  a primary printing could not be fetched (Google Books quota, no patent index text) and is probably longer. REPLACED
  by Melville, Bartleby, the Scrivener (1853): "At first Bartleby did an extraordinary quantity of writing. As if long
  famishing for something to copy, he seemed to gorge himself on my documents." - verbatim in Gutenberg 11231.
- Vertical Filing: Taylor 1911 (verbatim, Gutenberg 6435) MOVED to Office Management, whose pedia opens with Taylor.
  Vertical Filing first got a Dewey 1876 line, but batch NX quotes the same preface, so it now quotes Conan Doyle, A
  Scandal in Bohemia (1891), Holmes's index: "...he had adopted a system of docketing all paragraphs concerning men and
  things, so that it was difficult to name a subject or a person on which he could not at once furnish information."
  - verbatim in Gutenberg 1661 (the decade of the vertical file).
- Office Management: Parkinson (The Economist, 1955) was second-hand (Wikiquote); the Economist page refused the fetch.
  REPLACED by the Taylor quote above.
- Telework: Forster, The Machine Stops (1909) - verbatim in the Wikisource transcription, chapter I. quote_source updated.

## 5. Engine sense, balance
- Chains: `ReplacementBuildings` on the older building and the older one in the newer one's `PrereqOrBuildings`
  (built on top); no `ObsoleteTech` / `ObsoletesToBuilding` (decision 26 already met). Gates naming chain members name
  the chain (Somerset: Copying / Duplicating Room; Larkin: Clerical Office / Office Tower). Capstone gate on
  never-replaced buildings. Courthouse (live, never obsolete) and Paper as gates - can be met.
- Ordinary buildings are modest against their era's live buildings (gold / maintenance / education lines, 580-1685
  hammers). Wonders 1.23 / 1.19 x the median. No food. Telework Hub's AIR_POLLUTION -6 is a property source as live.
- Capstone strength not touched (decisions 23 / 25).

## 6. Art
- 20 rows, all looks-like briefs, silhouettes differ (press, drum duplicator, card tray, shelves of boxes, tower,
  shop window, ...). No flags or emblems. No change.

## Open
- Capstone counting-copies ratio - the capstone pass.


## Capstone pass (r14-th7, 2026-12-06; DECISIONS_R14 23 / 25)

Through `_work\gen_je.py` only (the capstone's own effects; gate, home, Type, name, texts' facts and art ids unchanged; strategy text states no numbers and is unchanged). Checks after the change: generator, `names_r14.py --batch` 0 clashes, `validate_r14.py` ERRORS: 0 WARNINGS: 0, `cost_r14.py check` 0 PRICE / WEAK, `verify_th5.py JE` 0 findings.

- Ratio: 3370 + 2 x 580 + 2 x 1685 = 7900, bar 62.1: ratio 0.44 -> 1.10 (value 27.3 -> 68.1).
- Changed: Stationer's Shop / Stenographers' Bureau / Office Tower +1 -> +3 gold, Records Centre +1 -> +3 research; flat +2 gold +3 research, -10 percent maintenance, education 4 unchanged.
