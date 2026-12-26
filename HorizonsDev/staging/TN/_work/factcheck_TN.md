# Fact check TN (the Tally) - independent checker, 2026-11-14

| text key | what the text says | verdict | correction, as ready-to-use wording | source |
|---|---|---|---|---|
| TXT_KEY_TECH_HZ_MECHANICAL_COMPUTATION_QUOTE | Lovelace, Note A: "We may say most aptly, that the Analytical Engine weaves algebraical patterns ..." | DUPLICATE (cross-batch; the wording itself is right) | Batch TL uses the same sentence for the Jacquard Loom, where it belongs. Replaced here by Lovelace's Note G: "The Analytical Engine has no pretensions whatever to originate anything. It can do whatever we know how to order it to perform." - Ada Lovelace (Note G, Scientific Memoirs vol. 3, 1843) | https://www.fourmilab.ch/babbage/sketch.html (Note G, verbatim) |
| TXT_KEY_BUILDING_HZ_NAPIERS_BONES_PEDIA | Napier's remark on the troubles of great multiplications "... and this little box was his first answer" | IMPRECISE (the remark is from the preface of the logarithms book of 1614; the rods were published in 1617, and "first" is not established) | "In the preface to his logarithms Napier wrote that nothing so troubled mathematical practice as the multiplications, divisions and extractions of great numbers, and the rods were his simpler answer." | https://mathshistory.st-andrews.ac.uk/Biographies/Napier/ |
| TXT_KEY_BUILDING_HZ_PASCALINE_PEDIA | "His son Blaise, aged nineteen, set out to build him a machine" (1642) | IMPRECISE (born 19 June 1623; sources give 18 for the start in 1642) | "His son Blaise, still in his teens, set out to build him a machine." | https://en.wikipedia.org/wiki/Pascal%27s_calculator |
| TXT_KEY_BUILDING_HZ_LIBER_ABACI_PEDIA | "The book persuaded Italian merchants to give up Roman numerals" | IMPRECISE (overstated: the change took some three centuries) | "The book did much to turn Italian merchants from Roman numerals to the new figures, and the abacus schools ..." | https://en.wikipedia.org/wiki/Liber_Abaci |

Quotations confirmed (no finding): Polybius 5.26.13 (Paton); Liber Abaci, Sigler translation (wording checked against the Horadam review PDF:
"With these nine figures and with sign 0 which the Arabs call zephir any number whatsoever is written"); Briggs's letter of 10 March 1615; Laplace 1814
(Wikiquote English); Shannon 1948 introduction; Jevons 1874 (8,616,460,799).

Wonders checked: Liber Abaci (1202, 1228, Bugia), Napier's Bones (Rabdologiae 1617), Pascaline (1642, 1645, ~50 prototypes, privilege 1649, nine survive),
Difference Engine (1822, 1823, 1832 section with Clement, about 25,000 parts and 4 tons, No. 2 built 1985-1991, printer 2002, 31 digits - all
confirmed on the Difference engine page), Mathematical Laboratory (14 May 1937, EDSAC 6 May 1949, textbook 1951, renamed 1970).

Author's doubts resolved: trapezitai (right), Exchequer from the chequered cloth (right), Halley and Breslau 1693 (right), Shannon's wartime
cryptography (right).

checked: 7 quotations, 5 wonders (4 WW + 1 NW), 0 events, 18 other texts; findings: 4 (3 IMPRECISE, 1 duplicate quotation)

## Applied

* Applied in `_work\gen_tn.py` (texts only, and the `quote_source` of the changed quotation): all four.
* Tool runs after the change:
  * `gen_tn.py`: `written: building XML, game text (70 keys), techs, art (13 rows), rehome, gp names, hints`
  * `verify_tn.py`: `verify_tn: OK (0 failures)`
  * `hz_validate.py <abs staging\TN>`: `ERRORS: 0   WARNINGS: 0` (same as before)
