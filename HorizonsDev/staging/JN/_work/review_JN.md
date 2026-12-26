# Review of batch JN (the Field Note) - r14-rev-t4, 2026-12-05

Generator backup before the review: `_work\gen_jn.py.pre-review.bak`.

## 1. Rebuild and re-check
- Before (author's notes): `ERRORS: 0  WARNINGS: 0`, 0 clashes, 0 PRICE / WEAK, verify_th5 0 findings.
- After: the same; CAPSTONE-LOW (inclusive 0.69) for the capstone pass.

## 2. Against the plan
- Techs = the 4 plan rows (Ethnography 89, Participant Observation 106, Cultural Repatriation 125, Cross-Cultural
  Survey 125; all >= 40, none `bGlobal`). 13 plan buildings present (verify_th5). Pitt Rivers (1884) on Industrial,
  Musee de l'Homme (1937) on Atomic: in their era. Capstone "Institute of Ethnology" is a generic name for a kind of
  institution (BAE 1879, Institut d'ethnologie mid-1920s as examples) on Cross-Cultural Survey: decision 26, stays.

## 3. Facts (the author's saved copies, re-read with whitespace normalised)
- Confirmed: Pitt Rivers 22,000 items, more than 600,000 now, Balfour, 2020 removal of human remains; Musee de l'Homme
  Rivet 1928, Passy wing, Kipling's If on 14 June 1940, 2015 reopening, March 2025 Sakalava skulls; HRAF 1935, 1949
  incorporation, slips until 1958, CD-ROM 1993, online 1997; potlatch at Village Island 1921, 45 arrested, Section 149
  deleted 1951, U'mista Society 1974, centre November 1980, ROM 1988; Boas 1883 / 1887 / 1899.
- No living person named (the Sarr-Savoy report is "a French report of 2018"; HRAF's Mark May is not named).
- Tone: living peoples and the takings / returns are told plainly and soberly. Kept.

## 4. Quotes (two replaced)
- Ethnography: Herodotus III.38, Macaulay 1890 - verbatim in Gutenberg 2707. OK.
- Participant Observation: Malinowski, Argonauts (1922) - verbatim in Gutenberg 55822. OK.
- Cultural Repatriation: "...must at all times be treated with dignity and respect" was known only through an NPS web
  page ("Congress recognized that ..."); no primary printing (Senate / House report) reachable. REPLACED by an epigraph
  from the statute, verified at law.cornell.edu (25 U.S.C. 3005(a)(1), NAGPRA section 7): "...shall expeditiously
  return such remains and associated funerary objects."
- Cross-Cultural Survey: Benedict, Patterns of Culture (1934) was Wikiquote only; archive.org copies are lending-only.
  REPLACED by Tylor, Primitive Culture (1871), chapter I, verbatim in Gutenberg 70458: "The condition of culture among
  the various societies of mankind... is a subject apt for the study of laws of human thought and action."

## 5. Engine sense, balance
- One chain, Ethnographic Museum -> Museum of World Cultures: ReplacementBuildings + built-on-top, no ObsoleteTech
  (decision 26 met). Pitt Rivers gate names both. Gates on live Museum / University (never replaced). Capstone gate on
  never-replaced buildings.
- Expedition Outfitter: `UnitCombatProdModifiers` / `UnitCombatFreeExperiences` on UNITCOMBAT_EXPLORER - validator
  accepts tags and identifier; a modest, local effect. Wonders 1.47 / 1.28 x the median (Pitt Rivers high but under
  1.6). Ordinary buildings research / culture / education lines of 800-1685 hammers - not above live neighbours. No food.
- Capstone strength not touched.

## 6. Art
- Briefs fine and distinct. The Community Heritage Centre's "great black and red thunderbird" (a living people's crest
  figure) became "a bold black and red formline design". No flags or emblems.

## Open
- Capstone counting-copies ratio - the capstone pass.


## Capstone pass (r14-th7, 2026-12-06; DECISIONS_R14 23 / 25)

Through `_work\gen_jn.py` only (the capstone's own effects; gate, home, Type, name, texts' facts and art ids unchanged; strategy text states no numbers and is unchanged). Checks after the change: generator, `names_r14.py --batch` 0 clashes, `validate_r14.py` ERRORS: 0 WARNINGS: 0, `cost_r14.py check` 0 PRICE / WEAK, `verify_th5.py JN` 0 findings.

- Ratio: 3370 + 2 x 800 + 2 x 1130 = 7230, bar 56.8: ratio 0.51 -> 1.05 (value 28.7 -> 59.5).
- Changed: Ethnological Society / Department of Anthropology / Area Files Centre +1 -> +2 research, Ethnographic Film Unit +1 -> +4 culture, flat research +4 -> +6.
