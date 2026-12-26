# Review of batch JU (the Lamp-bearer) - r14-rev-t4, 2026-12-05

Generator backup before the review: `_work\gen_ju.py.pre-review.bak`.

## 1. Rebuild and re-check
- Before: `ERRORS: 0  WARNINGS: 0`, 0 clashes, 0 PRICE / WEAK, 1 CAPSTONE-LOW (inclusive 0.65); verify_th5 JU 0 findings.
- After: the same (the Bacon quote was first 230 characters - R11-WORDS warning - and is now cut with an ellipsis).

## 2. Against the plan
- Techs = the 4 plan rows (Trained Nursing 99, Intensive Care 124, Palliative Care 125, Care Robotics 149; no effects).
  13 plan buildings (verify_th5). Scutari (1854) on an Industrial tech, St Christopher's (1967) on an Atomic tech: in
  their era. Capstone "College of Nursing" (1916) on Intensive Care (Atomic): within one era (decision 17). The name is
  generic (many colleges of nursing); the pedia tells the 1916 London college as the example - decision 26, stays.

## 3. Facts (the author's saved copies, re-read with whitespace normalised)
- Confirmed: Copenhagen 2,722 / 316 / 200 students / 90 to about 25 in a hundred / 1953 unit in a student-nurse
  classroom of the Municipal Hospital; ICU 2:1 against 4-5:1, 20 against 2 in a hundred beds; Nightingale 4,077 dead
  the first winter, Paget's DNB 42 to 2 per cent, first secular school, 45,000 pounds, 9 July 1860, Liverpool 16 May
  1865; College 27 March 1916, 34 members, 13,047 by 1919, most GNC seats, charter 1928; Saunders 1957, Tasma's 500
  pounds; assisted living about 31,000 facilities, 54 in a hundred aged 85+.
- No living person named (decision 19). Tone plain.

## 4. Quotes (two replaced)
- Trained Nursing: Nightingale, Notes on Nursing (1859), verbatim in Gutenberg 12439 (author). OK.
- Intensive Care: Lassen's Lancet title (1953) from PubMed - a document epigraph (decision 27). OK.
- Palliative Care: the Saunders saying was second-hand, in several variants, and is not even in the saved Wikipedia
  copy. REPLACED by Francis Bacon, The Advancement of Learning (1605), second book, verbatim in Gutenberg 5500 (Morley
  ed., modern spelling): "I esteem it the office of a physician not only to restore health, but to mitigate pain and
  dolors... when it may serve to make a fair and easy passage."
- Care Robotics: Asimov's First Law was second-hand, in copyright, and the "A robot may not ..." wording is the 1950
  book form, not the 1942 story's. REPLACED by Karel Capek, R.U.R. (1920), act I, Domin, tr. Paul Selver and Nigel
  Playfair (1923), verbatim in Gutenberg 59112: "The Robots will wash the feet of the beggar and prepare a bed for him
  in his house."
- notes_JU.md quote rows updated.

## 5. Engine sense, balance
- Chains Nursing School -> Faculty of Nursing, District Nurses' Station -> Community Health Centre: ReplacementBuildings
  + built-on-top, no ObsoleteTech (decision 26 met). Gates naming chain members name both (Scutari). Live gates name the
  live successors (Hospital / Medical Clinic -> Healthcare Megacomplex; Elementary / High -> Holographic School). Capstone
  prerequisites never replaced; its GBEC on the Nursing School keeps working until the city upgrades, then the Faculty's
  +2 takes over - fine.
- Ordinary buildings: health / happy / research lines modest for 870-3665 hammers; no food; the Earth only. Wonders 1.27 /
  1.31 x the median. `iHealRateChange` unvalued by the price model - flavour (author's note). Capstone strength not touched.

## 6. Art
- FIXED: the School Nurse's Room icon had a red cross on a cabinet - the Red Cross is a protected emblem (Geneva
  Conventions): now a plain white cabinet with a brass handle. The Community Health Centre's "green cross sign" became a
  pram and a bicycle by the door. The capstone icon was an enamel badge (an organisation's emblem): now a brass oil lamp on
  a closed register with a laurel sprig. Silhouettes distinct; no flags.

## Open
- Capstone counting-copies ratio - the capstone pass.


## Capstone pass (r14-th7, 2026-12-06; DECISIONS_R14 23 / 25)

Through `_work\gen_ju.py` only (the capstone's own effects; gate, home, Type, name, texts' facts and art ids unchanged; strategy text states no numbers and is unchanged). Checks after the change: generator, `names_r14.py --batch` 0 clashes, `validate_r14.py` ERRORS: 0 WARNINGS: 0, `cost_r14.py check` 0 PRICE / WEAK, `verify_th5.py JU` 0 findings.

- Ratio: 3370 + 2 x 870 + 2 x 1685 = 8480, bar 66.7: ratio 0.45 -> 1.07 (value 30.3 -> 71.1).
- Changed: Faculty of Nursing +2 -> +4 research, Nursing School +1 -> +3 research, new: Intensive Care Ward +2 research, Nurses' Home +1 gold; flat +2 health, +3 research, education 4 unchanged.
