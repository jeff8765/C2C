# Review of batch JY (the Type) - r14-rev-t3, 2026-12-05

## Checks, before -> after
- Before: gen ok; names 0 clashes; validator `ERRORS: 0  WARNINGS: 0`; cost check 13 ok, 0 PRICE / WEAK, 1 CAPSTONE-LOW;
  `verify_jy.py` `ERRORS 0 WARNINGS 0`.
- After: the same lines. CAPSTONE-LOW (National Printing Office, value 14.8, inclusive bar 26.9, ratio 0.55) is left to
  the decision-23 capstone pass.

## Against the plan
- 4 technologies = the 4 JY rows of `plan\techs_r14.tsv`, Types unchanged (cols 78 / 99 / 124 / 125). 10 ordinary,
  2 WW, capstone: all present.
- Decision 12: Imprimerie Royale (1640) and the First Folio (1623) on Punchcutting (Renaissance, col 78) - stay.
- Decision 17: the capstone National Printing Office (generic state press; splash about 1900; GPO 1860-61) on Hot
  Metal Typesetting (Industrial, col 99) - stays.
- Filmsetting Bureau obsoletes at Hypertext, not Digital Typography (same cost_col 85): Hypertext requires Digital
  Typography in the plan, so the Font Foundry is always buildable then - accepted.

## Facts (pages in `_work\src`, read by me; plus pages I fetched)
- Confirmed: Imprimerie (Louis XIII / Richelieu 1640, Louvre, Grecs du roi, 1792, 1813); First Folio (1623, 36 plays,
  18 first printed, Jaggard old and blind, about 750 printed, 235 survive, over a third at the Folger); GPO (joint
  resolution June 1860, opened 4 March 1861 with 350, 8,500 in 1972, passports, Warde's bronze broadside at the door);
  Linotype 90 keys; Lumitype / Photon 1949, book 1953, newspaper 1954.
- Quotes (decision 20):
  - Punchcutting: the Fournier line was second-hand (Wikipedia citing Mosley 1965). REPLACED by Joseph Moxon,
    Mechanick Exercises, 1683, checked in the De Vinne reprint 1896 (archive.org moxonsmechanicke11896moxo): "Letter-
    Cutting is a Handy-Work hitherto kept so conceal'd among the Artificers of it, that I cannot learn any one hath
    taught it any other." (long s modernised).
  - Hot Metal: "Printing should be invisible" is the TITLE of Warde's 1930 address (two pages agree); kept as an
    honest epigraph, the source column says so.
  - Phototypesetting: McLuhan's line was wikiquote only (the book is not open in print online). REPLACED by the first
    words of US patent 2,682,814 (Higonnet and Moyroud, filed 1949, granted 6 July 1954), read at Google Patents:
    "The present invention relates to photo-composing apparatus..." Both inventors are dead.
  - Digital Typography: Jobs (d. 2011) checked in the Stanford Report text of 2005 (archived): the wording is "serif
    and san serif typefaces, about varying the amount of space between..." - corrected.
- Decision 19: no living person named (TeX work told without Knuth; PostScript's creators not named).

## Changes (all through `gen_jy.py`)
1. The three quote fixes above and the Warde source note.
2. Text: "PostScript" dropped from the Digital Typography pedia (a brand name; the sentence reads "a page description
   language was created").
3. Art: First Folio button showed the engraved portrait (a real face) - now title page and verse columns; Font Foundry
   repeated the tech icon (letter outline with handles) - now a studio with monitors and pinned alphabet proofs.

## Engine sense and balance
- Production-modifier targets live: BUILDING_BOOK_PUBLISHER (Printing Press, +1/+1/+1, education 15) and
  BUILDING_FACTORY_NEWSPAPERS (Assembly Line). Ordinary buildings sit at or below the Book Publisher line for their era;
  cost check finds none WEAK or overpriced.
- Chains: Punchcutter's Bench -> Type Design Studio (Phototypesetting), Type Foundry -> Matrix Works and Jobbing
  Printer -> Composing Room (Hot Metal), Filmsetting Bureau -> Font Foundry (Hypertext). Imprimerie lists Bench + Design
  Studio and the First Folio Jobbing Printer + Composing Room in `PrereqOrBuildings`; the capstone gates on Specimen
  Room and Composing Room (never obsolete). No lock-out.
- Imprimerie Royale 20.7 against 14.2 (1.46 x), kept: about 7 of the model's points are the +1 culture per Bench AND
  per Design Studio, but a city has one or the other (the Bench becomes the Studio), so the model counts that bonus
  twice; the real worth is near the median. Gate pop 6 and a Bench.

## Open
- Capstone 0.55 of the inclusive bar: the decision-23 pass.
